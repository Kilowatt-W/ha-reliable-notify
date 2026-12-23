"""Durable SQLite queue: one transaction per fan-out operation, at-least-once."""
from __future__ import annotations
import asyncio
import json
import hashlib
import os
import shutil
import tempfile
import sqlite3
import time
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode
import hashlib
from pathlib import Path

MAX_COMPLETED_ARCHIVE_BYTES = 32 * 1024 * 1024

# Companion app commands: no notification a person sees.
COMPANION_COMMANDS = frozenset({
    "clear_notification", "remove_channel", "request_location_update", "clear_badge",
    "update_complications", "update_widgets", "start_live_activity",
})
# Archive rows for the histories; the archive itself keeps sent commands.
NO_COMMAND = "trim(message) NOT IN (" + ",".join(f"'{name}'" for name in sorted(COMPANION_COMMANDS)) + ")"

def _ensure_companion_tag(payload, key):
    updated=dict(payload)
    nested=dict(updated.get("data") or {})
    nested.setdefault("tag","rn_"+hashlib.sha256(key.encode("utf-8")).hexdigest()[:24])
    updated["data"]=nested
    return updated


PRIORITY_ORDER = "CASE priority WHEN 'critical' THEN 0 WHEN 'warning' THEN 1 ELSE 2 END"


INCIDENT_ACTIONS = ("ack", "snooze", "escalate", "resolve", "reopen", "reactivate", "close")
# Store action -> action name in history and in the reliable_notify_incident event.
INCIDENT_EVENTS = {"ack": "acknowledged", "snooze": "snoozed", "escalate": "escalated", "resolve": "resolved",
                   "reopen": "reopened", "reactivate": "reactivated", "close": "closed"}
# "By" of the acknowledgement made by incident.auto_acknowledge when the cause is gone.
AUTO_ACKNOWLEDGE = "auto_acknowledge"
# Open, unacknowledged, not snoozed, and (if resolved) still configured to remind.
ESCALATING = ("acknowledged_at IS NULL AND closed_at IS NULL AND (snoozed_until IS NULL OR snoozed_until<=?) "
              "AND (resolved_at IS NULL OR escalate_while_resolved=1)")


def incident_state(row):
    """active | resolved | acknowledged (cause still present) | closed."""
    if row["closed_at"] is not None:
        return "closed"
    if row["acknowledged_at"] is not None:
        return "acknowledged"
    if row["resolved_at"] is not None:
        return "resolved"
    return "active"


def incident_record(row, now=None):
    """Public view of an incident (no transport data, no message payload)."""
    now = now or time.time()
    steps = json.loads(row["steps_json"] or "[]")
    snoozed = row["snoozed_until"] if row["snoozed_until"] and row["snoozed_until"] > now else None
    return {
        "dedup_key": row["ack_key"], "title": row["title"], "message": row["message"],
        "display_text": row["display_text"], "priority": row["priority"], "area": row["area"],
        "message_type": row["message_type"], "state": incident_state(row), "incident": bool(row["incident"]),
        "opened_at": row["opened_at"] or row["created_at"], "resolved_at": row["resolved_at"],
        "resolved_by": row["resolved_by"], "acknowledged_at": row["acknowledged_at"],
        "acknowledged_by": row["acknowledged_by"], "closed_at": row["closed_at"], "snoozed_until": snoozed,
        "escalation_step": row["next_step"], "escalation_steps": len(steps),
        "escalate_while_resolved": bool(row["escalate_while_resolved"]),
        "source_entity": row["source_entity"],
        "problem_states": json.loads(row["problem_states_json"]) if row["problem_states_json"] else None,
        "resolve_after": row["resolve_after"], "auto_close_after": row["auto_close_after"],
        "clear_since": row["clear_since"], "mirror": row["mirror"],
        "auto_acknowledge": bool(row["auto_acknowledge"]),
    }


def failure_category(detail, status="dead"):
    """Category of a stored failure text: '[network] OSError: ...' -> 'network'.

    Entries written before 3.4.0 look like 'OSError: network'.
    """
    text = (detail or "").strip()
    if text.startswith("[") and "]" in text:
        return text[1:text.index("]")] or "unknown"
    if ": " in text:
        tail = text.rsplit(": ", 1)[1].strip()
        if tail.replace("_", "").isalpha() and tail.islower():
            return tail
    return "ttl_expired" if status == "expired" else "unknown"


class QueueStore:
    def __init__(self, path):
        self.path = Path(path)
        self._lock = asyncio.Lock()

    def _execute(self, op, *args):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        con = sqlite3.connect(self.path, timeout=15)
        try:
            con.execute("PRAGMA busy_timeout=15000")
            con.execute("PRAGMA journal_mode=WAL")
            con.execute("""CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                message TEXT NOT NULL, title TEXT, target TEXT NOT NULL,
                priority TEXT NOT NULL, dedup_key TEXT, expires_at REAL,
                attempts INTEGER NOT NULL DEFAULT 0, next_attempt REAL NOT NULL,
                created_at REAL NOT NULL, last_error TEXT)""")
            cols = {r[1] for r in con.execute("PRAGMA table_info(messages)")}
            for name, definition in (("action", "TEXT NOT NULL DEFAULT 'notify.send_message'"),
                                     ("payload_json", "TEXT NOT NULL DEFAULT '{}'"),
                                     ("lease_until", "REAL"), ("media_path", "TEXT"),
                                     ("media_paths_json", "TEXT NOT NULL DEFAULT '[]'")):
                if name not in cols:
                    con.execute(f"ALTER TABLE messages ADD COLUMN {name} {definition}")
            con.execute("""CREATE TABLE IF NOT EXISTS acknowledgements (
                ack_key TEXT PRIMARY KEY, message_id INTEGER NOT NULL,
                title TEXT, message TEXT NOT NULL, priority TEXT NOT NULL,
                created_at REAL NOT NULL, steps_json TEXT NOT NULL,
                next_step INTEGER NOT NULL DEFAULT 0,
                acknowledged_at REAL, acknowledged_by TEXT
            )""")
            cols_ack={r[1] for r in con.execute("PRAGMA table_info(acknowledgements)")}
            if "action_id" not in cols_ack:
                con.execute("ALTER TABLE acknowledgements ADD COLUMN action_id TEXT")
            # 3.6.0 incident lifecycle (alarm window): opened/snoozed/resolved/closed.
            for name, definition in (("opened_at", "REAL"), ("snoozed_until", "REAL"),
                                     ("resolved_at", "REAL"), ("resolved_by", "TEXT"),
                                     ("closed_at", "REAL"), ("incident", "INTEGER NOT NULL DEFAULT 0"),
                                     ("display_text", "TEXT"), ("area", "TEXT"), ("message_type", "TEXT"),
                                     ("escalate_while_resolved", "INTEGER NOT NULL DEFAULT 1"),
                                     # 3.7.0: watched cause and timers
                                     ("source_entity", "TEXT"), ("problem_states_json", "TEXT"),
                                     ("resolve_after", "INTEGER NOT NULL DEFAULT 0"),
                                     ("auto_close_after", "INTEGER NOT NULL DEFAULT 0"), ("clear_since", "REAL"),
                                     ("mirror", "TEXT"),
                                     # 3.12.0: resolving also acknowledges
                                     ("auto_acknowledge", "INTEGER NOT NULL DEFAULT 0")):
                if name not in cols_ack:
                    con.execute(f"ALTER TABLE acknowledgements ADD COLUMN {name} {definition}")
                    if name == "opened_at":
                        con.execute("UPDATE acknowledgements SET opened_at=created_at WHERE opened_at IS NULL")
                    if name == "closed_at":
                        # Before 3.6 an acknowledgement ended the incident.
                        con.execute("""UPDATE acknowledgements SET closed_at=acknowledged_at
                            WHERE acknowledged_at IS NOT NULL""")
            for (key,) in con.execute("SELECT ack_key FROM acknowledgements WHERE action_id IS NULL"):
                digest=hashlib.sha256(key.encode("utf8")).hexdigest()[:16]
                con.execute("UPDATE acknowledgements SET action_id=? WHERE ack_key=?",(digest,key))
            con.execute("CREATE INDEX IF NOT EXISTS idx_ack_action ON acknowledgements(action_id)")
            con.execute("""CREATE TABLE IF NOT EXISTS incident_events (
                event_id INTEGER PRIMARY KEY AUTOINCREMENT, ack_key TEXT NOT NULL,
                action TEXT NOT NULL, by TEXT, state TEXT NOT NULL, occurred_at REAL NOT NULL)""")
            con.execute("CREATE INDEX IF NOT EXISTS idx_incident_events_key ON incident_events(ack_key,occurred_at)")
            con.execute("CREATE INDEX IF NOT EXISTS idx_ack_active ON acknowledgements(acknowledged_at,created_at)")
            con.execute("""CREATE TABLE IF NOT EXISTS send_rate_windows (
                bucket TEXT PRIMARY KEY, window_start REAL NOT NULL,
                attempts INTEGER NOT NULL DEFAULT 0)""")
            con.execute("""CREATE TABLE IF NOT EXISTS telegram_receipts (
                chat_id INTEGER NOT NULL,
                message_id INTEGER NOT NULL,
                queue_id INTEGER NOT NULL,
                dedup_key TEXT,
                created_at REAL NOT NULL,
                PRIMARY KEY(chat_id,message_id)
            )""")
            con.execute("CREATE INDEX IF NOT EXISTS idx_tg_receipts_dedup ON telegram_receipts(dedup_key,created_at)")

            message_cols = {r[1] for r in con.execute("PRAGMA table_info(messages)")}
            if "occurrences" not in message_cols:
                con.execute("ALTER TABLE messages ADD COLUMN occurrences INTEGER NOT NULL DEFAULT 1")
            if "first_failed_at" not in message_cols:
                # Start of the current failing streak; drives the time-based give-up.
                con.execute("ALTER TABLE messages ADD COLUMN first_failed_at REAL")
            con.execute("CREATE INDEX IF NOT EXISTS idx_due ON messages(next_attempt)")
            con.execute("CREATE INDEX IF NOT EXISTS idx_dedup ON messages(dedup_key,target,action)")
            con.execute("CREATE TABLE IF NOT EXISTS metrics (key TEXT PRIMARY KEY,value INTEGER NOT NULL DEFAULT 0)")
            con.execute("""CREATE TABLE IF NOT EXISTS dead_letters (
                id INTEGER PRIMARY KEY, message TEXT NOT NULL, title TEXT,
                target TEXT NOT NULL, priority TEXT NOT NULL, dedup_key TEXT,
                expires_at REAL, attempts INTEGER NOT NULL, next_attempt REAL NOT NULL,
                created_at REAL NOT NULL, last_error TEXT, action TEXT NOT NULL,
                payload_json TEXT NOT NULL, lease_until REAL, failed_at REAL NOT NULL, media_path TEXT)""")
            dead_cols = {r[1] for r in con.execute("PRAGMA table_info(dead_letters)")}
            if "media_path" not in dead_cols:
                con.execute("ALTER TABLE dead_letters ADD COLUMN media_path TEXT")
            if "media_paths_json" not in dead_cols:
                con.execute("ALTER TABLE dead_letters ADD COLUMN media_paths_json TEXT NOT NULL DEFAULT '[]'")
            if "occurrences" not in dead_cols:
                con.execute("ALTER TABLE dead_letters ADD COLUMN occurrences INTEGER NOT NULL DEFAULT 1")
            if "first_failed_at" not in dead_cols:
                con.execute("ALTER TABLE dead_letters ADD COLUMN first_failed_at REAL")
            con.execute("""CREATE TABLE IF NOT EXISTS delivery_history (
                history_id INTEGER PRIMARY KEY AUTOINCREMENT, message_id INTEGER,
                target TEXT NOT NULL, action TEXT NOT NULL, priority TEXT NOT NULL,
                status TEXT NOT NULL, attempts INTEGER NOT NULL, occurred_at REAL NOT NULL,
                detail TEXT)""")
            history_cols={col[1] for col in con.execute("PRAGMA table_info(delivery_history)")}
            if "duration_ms" not in history_cols:
                con.execute("ALTER TABLE delivery_history ADD COLUMN duration_ms INTEGER")
            con.execute("CREATE INDEX IF NOT EXISTS idx_history_time ON delivery_history(occurred_at)")
            con.execute("CREATE INDEX IF NOT EXISTS idx_history_action_time ON delivery_history(action,occurred_at)")
            con.execute("CREATE INDEX IF NOT EXISTS idx_queue_dedup_route ON messages(dedup_key,target,action,lease_until)")
            con.execute("CREATE INDEX IF NOT EXISTS idx_dead_priority_age ON dead_letters(priority,failed_at)")
            con.execute("""CREATE TABLE IF NOT EXISTS delivery_daily (
                day TEXT NOT NULL, action TEXT NOT NULL, status TEXT NOT NULL,
                events INTEGER NOT NULL DEFAULT 0, total_latency_ms INTEGER NOT NULL DEFAULT 0,
                PRIMARY KEY(day,action,status)
            )""")
            if con.execute("SELECT COUNT(*) FROM delivery_daily").fetchone()[0]==0:
                con.execute("""INSERT INTO delivery_daily(day,action,status,events,total_latency_ms)
                    SELECT date(occurred_at,'unixepoch'),action,status,COUNT(*),
                           COALESCE(SUM(duration_ms),0)
                    FROM delivery_history WHERE status!='retry' GROUP BY 1,2,3""")
            con.execute("""CREATE TABLE IF NOT EXISTS message_archive (
                id INTEGER PRIMARY KEY, title TEXT, message TEXT NOT NULL,
                target TEXT NOT NULL, action TEXT NOT NULL, priority TEXT NOT NULL,
                status TEXT NOT NULL, created_at REAL NOT NULL, updated_at REAL NOT NULL,
                attempts INTEGER NOT NULL DEFAULT 0, last_error TEXT)""")
            con.execute("CREATE INDEX IF NOT EXISTS idx_archive_recent ON message_archive(created_at DESC)")
            archive_cols = {r[1] for r in con.execute("PRAGMA table_info(message_archive)")}
            if "message_type" not in archive_cols:
                con.execute("ALTER TABLE message_archive ADD COLUMN message_type TEXT NOT NULL DEFAULT 'info'")
            if "retention_days" not in archive_cols:
                con.execute("ALTER TABLE message_archive ADD COLUMN retention_days INTEGER NOT NULL DEFAULT 30")
            con.execute("""DELETE FROM message_archive WHERE
                (retention_days=0 OR updated_at <= ?-(retention_days*86400))
                AND id NOT IN (SELECT id FROM messages UNION SELECT id FROM dead_letters)""",
                (time.time(),))
            con.execute("""DELETE FROM message_archive WHERE id IN (
                SELECT id FROM message_archive WHERE id NOT IN
                (SELECT id FROM messages UNION SELECT id FROM dead_letters)
                ORDER BY updated_at DESC,id DESC LIMIT -1 OFFSET 2000)""")
            # 3.10.0: notifications sent past Reliable Notify (direct notify calls).
            con.execute("""CREATE TABLE IF NOT EXISTS external_notifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT, occurred_at REAL NOT NULL,
                service TEXT NOT NULL, targets_json TEXT NOT NULL, title TEXT, message TEXT NOT NULL,
                details_json TEXT NOT NULL DEFAULT '{}', tag TEXT,
                origin_kind TEXT NOT NULL DEFAULT 'unknown', origin_entity TEXT, origin_name TEXT,
                user_id TEXT, context_id TEXT, status TEXT NOT NULL DEFAULT 'called',
                status_at REAL, answer TEXT)""")
            con.execute("CREATE INDEX IF NOT EXISTS idx_external_time ON external_notifications(occurred_at)")
            con.execute("CREATE INDEX IF NOT EXISTS idx_external_tag ON external_notifications(tag,occurred_at)")
            # Cap completed message bodies at 32 MiB even if individual
            # messages are unusually long. Pending/dead bodies are protected.
            con.execute("""DELETE FROM message_archive WHERE id IN (
                SELECT id FROM (
                    SELECT id, SUM(LENGTH(CAST(message AS BLOB))
                      + LENGTH(CAST(COALESCE(title,'') AS BLOB)))
                      OVER (ORDER BY updated_at DESC,id DESC) AS running_bytes
                    FROM message_archive WHERE id NOT IN
                    (SELECT id FROM messages UNION SELECT id FROM dead_letters)
                ) WHERE running_bytes > ?)""",(MAX_COMPLETED_ARCHIVE_BYTES,))
            result = op(con, *args)
            con.commit()
            return result
        finally:
            con.close()

    async def _run(self, op, *args):
        async with self._lock:
            return await asyncio.to_thread(self._execute, op, *args)

    async def enqueue_many(self, items, limit):
        now = time.time()
        def op(con):
            self._expire_due(con, now)
            current = con.execute("SELECT COUNT(*) FROM messages").fetchone()[0]
            replacements = set()
            for item in items:
                if item.get("strategy") == "replace" and item.get("dedup_key"):
                    row = con.execute("""SELECT COUNT(*) FROM messages
                        WHERE dedup_key=? AND target=? AND action=?
                        AND (lease_until IS NULL OR lease_until<=?)""",
                        (item["dedup_key"], item["target"], item["action"], now)).fetchone()
                    # The conservative reservation counts duplicates at most once.
                    replacements.add((item["dedup_key"], item["target"], item["action"]))
            removable = sum(con.execute("""SELECT COUNT(*) FROM messages WHERE
                dedup_key=? AND target=? AND action=? AND (lease_until IS NULL OR lease_until<=?)""",
                (*k, now)).fetchone()[0] for k in replacements)
            if current - removable + len(items) > limit:
                raise OverflowError("Reliable Notify queue capacity exceeded")
            ids = []
            for item in items:
                if item.get("strategy") == "replace" and item.get("dedup_key"):
                    key=(item["dedup_key"],item["target"],item["action"],now)
                    con.execute("""UPDATE message_archive SET status='replaced',updated_at=?
                        WHERE id IN (SELECT id FROM messages WHERE dedup_key=? AND target=? AND action=?
                        AND (lease_until IS NULL OR lease_until<=?))""",(now,*key))
                    con.execute("""DELETE FROM messages WHERE dedup_key=? AND target=? AND action=?
                        AND (lease_until IS NULL OR lease_until<=?)""",key)
                transport_payload=item.get("payload") or {}
                if item.get("dedup_key") and item["action"].startswith("notify.mobile_app_"):
                    transport_payload=_ensure_companion_tag(transport_payload,item["dedup_key"])
                payload = json.dumps(transport_payload, ensure_ascii=False, allow_nan=False)
                if item.get("strategy")=="digest":
                    if not item.get("dedup_key"):
                        raise ValueError("digest requires dedup_key")
                    existing=con.execute("""SELECT id,occurrences FROM messages WHERE
                        dedup_key=? AND action=? AND target=? AND priority=?
                        AND next_attempt>? AND (lease_until IS NULL OR lease_until<=?)
                        ORDER BY id DESC LIMIT 1""",
                        (item["dedup_key"],item["action"],item["target"],item["priority"],now,now)).fetchone()
                    if existing:
                        count=existing[1]+1
                        summary=f"{count} events (latest): {item['message']}"
                        # Preserve the first queued transport payload (including
                        # Companion deep links and tags) for the entire digest.
                        con.execute("""UPDATE messages SET message=?,occurrences=?
                            WHERE id=?""",(summary,count,existing[0]))
                        con.execute("UPDATE message_archive SET message=?,updated_at=? WHERE id=?",
                                    (summary,now,existing[0]))
                        ids.append(existing[0])
                        continue
                cur = con.execute("""INSERT INTO messages(message,title,target,priority,dedup_key,
                    expires_at,next_attempt,created_at,action,payload_json,media_path,media_paths_json)
                    VALUES(?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (item["message"], item.get("title"), item["target"], item["priority"],
                     item.get("dedup_key"), now + item["ttl"] if item.get("ttl") else None,
                     max(now,item.get("not_before",now),
                         now+item.get("digest_window_seconds",0) if item.get("strategy")=="digest" else now),
                     now, item["action"], payload, item.get("media_path"),
                     json.dumps(item.get("media_paths", []))))
                ident = cur.lastrowid
                ids.append(ident)
                status = 'staged' if item["action"] == 'reliable_notify.staged' else 'queued'
                con.execute("""INSERT INTO message_archive
                    (id,title,message,target,action,priority,status,created_at,updated_at,
                     message_type,retention_days)
                    VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
                    (ident,item.get('title'),item['message'],item['target'],
                     item['action'],item['priority'],status,now,now,
                     item.get('message_type') or item['priority'],
                     item.get('archive_days',30)))
                archive_url = item.get('archive_url')
                if archive_url and item.get('archive_days',30) > 0 and item['action'].startswith('notify.mobile_app_'):
                    notification = dict(transport_payload)
                    phone_data = dict(notification.get('data') or {})
                    if not phone_data.get('url') and not phone_data.get('clickAction'):
                        parts = urlsplit(archive_url)
                        query = [(k,v) for k,v in parse_qsl(parts.query,keep_blank_values=True) if k!='rn_message']
                        query.append(('rn_message',str(ident)))
                        link = urlunsplit((parts.scheme,parts.netloc,parts.path,urlencode(query),parts.fragment))
                        phone_data['url'] = link
                        phone_data['clickAction'] = link
                        notification['data'] = phone_data
                        con.execute("UPDATE messages SET payload_json=? WHERE id=?",
                                    (json.dumps(notification,ensure_ascii=False),ident))
            # Register acknowledgement plan in the same transaction as enqueue.
            if items and items[0].get("ack_plan"):
                ack=items[0]["ack_plan"]
                incident=ack.get("incident") or {}
                # Re-reporting an open incident keeps its opening time ("since");
                # after it was acknowledged or closed a new episode starts.
                con.execute("""INSERT INTO acknowledgements(
                    ack_key,message_id,title,message,priority,created_at,steps_json,
                    next_step,acknowledged_at,acknowledged_by,action_id,opened_at,
                    snoozed_until,resolved_at,resolved_by,closed_at,incident,display_text,
                    area,message_type,escalate_while_resolved,source_entity,problem_states_json,
                    resolve_after,auto_close_after,clear_since,mirror,auto_acknowledge)
                    VALUES(?,?,?,?,?,?,?,0,NULL,NULL,?,?,NULL,NULL,NULL,NULL,?,?,?,?,?,?,?,?,?,NULL,?,?)
                    ON CONFLICT(ack_key) DO UPDATE SET
                    message_id=excluded.message_id,title=excluded.title,
                    message=excluded.message,priority=excluded.priority,
                    created_at=excluded.created_at,steps_json=excluded.steps_json,
                    next_step=0,acknowledged_at=NULL,acknowledged_by=NULL,
                    action_id=excluded.action_id,
                    opened_at=CASE WHEN acknowledgements.closed_at IS NULL
                        AND acknowledgements.acknowledged_at IS NULL
                        THEN COALESCE(acknowledgements.opened_at,excluded.opened_at)
                        ELSE excluded.opened_at END,
                    snoozed_until=NULL,resolved_at=NULL,resolved_by=NULL,closed_at=NULL,
                    incident=excluded.incident,display_text=excluded.display_text,
                    area=excluded.area,message_type=excluded.message_type,
                    escalate_while_resolved=excluded.escalate_while_resolved,
                    source_entity=excluded.source_entity,problem_states_json=excluded.problem_states_json,
                    resolve_after=excluded.resolve_after,auto_close_after=excluded.auto_close_after,
                    clear_since=NULL,mirror=excluded.mirror,
                    auto_acknowledge=excluded.auto_acknowledge""",
                    (ack["key"],ids[0],items[0].get("title"),items[0]["message"],
                     items[0]["priority"],now,json.dumps(ack["steps"]),
                     hashlib.sha256(ack["key"].encode("utf8")).hexdigest()[:16],now,
                     1 if ack.get("incident") is not None else 0,incident.get("display_text"),
                     incident.get("area"),ack.get("message_type"),
                     0 if incident.get("escalate_while_resolved") is False else 1,
                     incident.get("source_entity"),
                     json.dumps(incident["problem_states"]) if incident.get("problem_states") else None,
                     int(incident.get("resolve_after") or 0),int(incident.get("auto_close_after") or 0),
                     incident.get("mirror"),1 if incident.get("auto_acknowledge") is True else 0))
                con.execute("""INSERT INTO incident_events(ack_key,action,by,state,occurred_at)
                    VALUES(?,'created','enqueue','active',?)""",(ack["key"],now))
            return ids
        return await self._run(op)

    async def enqueue(self, message, title, target, priority, ttl, dedup_key,
                      strategy, limit, action="notify.send_message", payload=None):
        result = await self.enqueue_many([dict(message=message, title=title, target=target,
            priority=priority, ttl=ttl, dedup_key=dedup_key, strategy=strategy,
            action=action, payload=payload)], limit)
        return result[0]

    async def claim_due(self, lease_seconds=90, lane=None, rate_limit_per_minute=10):
        """Claim one due job, atomically reserving noncritical send-rate budget."""
        if type(rate_limit_per_minute) is not int or not 1<=rate_limit_per_minute<=1000:
            raise ValueError("rate_limit_per_minute must be 1..1000")
        now = time.time()
        def op(con):
            self._expire_due(con, now)
            con.row_factory=sqlite3.Row
            lane_clause = ("AND action LIKE 'telegram_bot.%'" if lane == "telegram" else
                           "AND action NOT LIKE 'telegram_bot.%' AND action != 'smtp.send_message' AND action != 'reliable_notify.staged'" if lane == "notify" else
                           "AND action = 'smtp.send_message'" if lane == "smtp" else "AND action != 'reliable_notify.staged'")
            candidates=con.execute(f"""SELECT * FROM messages WHERE next_attempt<=?
                AND (lease_until IS NULL OR lease_until<=?)
                AND (expires_at IS NULL OR expires_at>?) {lane_clause}
                ORDER BY {PRIORITY_ORDER},created_at,id LIMIT 500""",(now,now,now)).fetchall()
            for item in candidates:
                if item["priority"]!="critical":
                    bucket=item["action"]+":"+item["target"]
                    row=con.execute("SELECT window_start,attempts FROM send_rate_windows WHERE bucket=?",
                                    (bucket,)).fetchone()
                    if row and now-row["window_start"]<60 and row["attempts"]>=rate_limit_per_minute:
                        until=max(now+1,row["window_start"]+60)
                        con.execute("UPDATE messages SET next_attempt=? WHERE id=?",(until,item["id"]))
                        continue
                    if row and now-row["window_start"]<60:
                        con.execute("UPDATE send_rate_windows SET attempts=attempts+1 WHERE bucket=?",(bucket,))
                    else:
                        con.execute("""INSERT INTO send_rate_windows(bucket,window_start,attempts)
                            VALUES(?,?,1) ON CONFLICT(bucket) DO UPDATE
                            SET window_start=excluded.window_start,attempts=1""",(bucket,now))
                con.execute("UPDATE messages SET lease_until=? WHERE id=?",(now+lease_seconds,item["id"]))
                return dict(item)
            return None
        return await self._run(op)

    async def next_due(self):
        now = time.time()
        def op(con):
            con.row_factory = sqlite3.Row
            row = con.execute(f"""SELECT * FROM messages WHERE next_attempt<=?
                AND (lease_until IS NULL OR lease_until<=?)
                AND (expires_at IS NULL OR expires_at>?) AND action != 'reliable_notify.staged'
                ORDER BY {PRIORITY_ORDER},created_at,id LIMIT 1""", (now,now,now)).fetchone()
            return dict(row) if row else None
        return await self._run(op)

    async def suppress(self, identifier):
        """Permanently drop an obsolete state-guarded delivery, not a failure."""
        now=time.time()
        def op(con):
            row=con.execute("SELECT target,action,priority,attempts FROM messages WHERE id=?",(identifier,)).fetchone()
            if con.execute("DELETE FROM messages WHERE id=?",(identifier,)).rowcount:
                self._history(con,identifier,row,"suppressed",None)
                con.execute("UPDATE message_archive SET status='suppressed',updated_at=? WHERE id=?",(now,identifier))
                con.execute("DELETE FROM message_archive WHERE id=? AND retention_days=0",(identifier,))
                return 1
            return 0
        return await self._run(op)

    async def succeeded(self, identifier):
        def op(con):
            row = con.execute("SELECT target,action,priority,attempts FROM messages WHERE id=?",(identifier,)).fetchone()
            if con.execute("DELETE FROM messages WHERE id=?", (identifier,)).rowcount:
                self._inc(con,"sent")
                self._history(con, identifier, row, "sent", None)
                con.execute("UPDATE message_archive SET status='sent',updated_at=?,attempts=? WHERE id=?",
                            (time.time(), (row[3] if row else 0)+1, identifier))
                con.execute("DELETE FROM message_archive WHERE id=? AND retention_days=0",(identifier,))
        await self._run(op)

    def _expire_due(self, con, now):
        """Drop messages past their TTL and record them, so they never vanish silently."""
        rows = con.execute("""SELECT id,target,action,priority,attempts,last_error FROM messages
            WHERE expires_at IS NOT NULL AND expires_at<=?""", (now,)).fetchall()
        for row in rows:
            detail = row[5] or "[ttl_expired] expired before delivery"
            self._history(con, row[0], (row[1], row[2], row[3], row[4]), "expired", detail)
            con.execute("UPDATE message_archive SET status='expired',updated_at=?,last_error=? WHERE id=?",
                        (now, detail[:300], row[0]))
            con.execute("DELETE FROM messages WHERE id=?", (row[0],))
        if rows:
            self._inc(con, "expired")
        return len(rows)

    @staticmethod
    def _inc(con, key):
        con.execute("INSERT INTO metrics(key,value) VALUES (?,1) ON CONFLICT(key) DO UPDATE SET value=value+1", (key,))

    @staticmethod
    def _history(con, identifier, row, status, detail, daily=True):
        if row is not None:
            created=con.execute("SELECT created_at FROM message_archive WHERE id=?",(identifier,)).fetchone()
            duration=max(0,int((time.time()-created[0])*1000)) if created else None
            con.execute("""INSERT INTO delivery_history(message_id,target,action,priority,status,
                attempts,occurred_at,detail,duration_ms) VALUES (?,?,?,?,?,?,?,?,?)""",
                (identifier,row[0],row[1],row[2],status,row[3],time.time(),(detail or "")[:300],duration))
            if daily:
                con.execute("""INSERT INTO delivery_daily(day,action,status,events,total_latency_ms)
                    VALUES(date(?,'unixepoch'),?,?,1,?)
                    ON CONFLICT(day,action,status) DO UPDATE SET
                        events=events+1,total_latency_ms=total_latency_ms+excluded.total_latency_ms""",
                        (time.time(),row[1],status,duration or 0))
            # Bound history to 2000 entries and 30 days.
            con.execute("DELETE FROM delivery_history WHERE occurred_at<?",(time.time()-30*86400,))
            con.execute("""DELETE FROM delivery_history WHERE history_id NOT IN
                (SELECT history_id FROM delivery_history ORDER BY history_id DESC LIMIT 2000)""")

    async def failed(self, identifier, attempts, error, base_interval, max_attempts=12,
                     permanent=False, max_delay=3600, retry_after=None, category='unknown',
                     max_hours=0):
        """Record a failed attempt; returns 'dead', 'retry' or None (job gone).

        Gives up when the error is permanent, ``max_attempts`` is reached
        (0/None = unlimited) or the job has been failing for ``max_hours``.
        """
        delay = min(max_delay, base_interval * (2 ** min(max(0,attempts-1),10)))
        if retry_after is not None:
            delay = max(delay, retry_after)
        def op(con):
            con.row_factory = sqlite3.Row
            row = con.execute("SELECT * FROM messages WHERE id=?", (identifier,)).fetchone()
            if not row:
                return None
            self._inc(con,"failures")
            now = time.time()
            first = row["first_failed_at"] if "first_failed_at" in row.keys() and row["first_failed_at"] else now
            timed_out = bool(max_hours) and now - first >= max_hours * 3600
            detail = error + (f" (gave up after {max_hours} h)" if timed_out and not permanent else "")
            if permanent or (max_attempts and attempts >= max_attempts) or timed_out:
                record = dict(row)
                record.update(attempts=attempts, last_error=f"[{category}] {detail}"[:1000], lease_until=None,
                              first_failed_at=first)
                fields = [k for k in record if k != "failed_at"]
                con.execute(f"INSERT INTO dead_letters ({','.join(fields)},failed_at) VALUES ({','.join('?' for _ in fields)},?)",
                            (*[record[k] for k in fields], time.time()))
                con.execute("DELETE FROM messages WHERE id=?", (identifier,))
                con.execute("UPDATE message_archive SET status='dead',updated_at=?,attempts=?,last_error=? WHERE id=?",
                            (now, attempts, f'[{category}] {detail}'[:300], identifier))
                self._inc(con,"dead_letters")
                self._history(con,identifier,(row["target"],row["action"],row["priority"],attempts),"dead",
                              f"[{category}] {detail}")
                return "dead"
            con.execute("""UPDATE messages SET attempts=?,last_error=?,next_attempt=?,lease_until=NULL,
                first_failed_at=? WHERE id=?""",
                (attempts,f"[{category}] {error}"[:1000],now+delay,first,identifier))
            con.execute("UPDATE message_archive SET status='retry',updated_at=?,attempts=?,last_error=? WHERE id=?",
                        (now,attempts,f'[{category}] {error}'[:300],identifier))
            # Failed attempts are visible in the failure analysis with time and channel (3.11.0);
            # long-term daily statistics keep counting deliveries only.
            self._history(con,identifier,(row["target"],row["action"],row["priority"],attempts),"retry",
                          f"[{category}] {error}",daily=False)
            return "retry"
        return await self._run(op)

    async def metric_value(self, key, default=0):
        row = await self._run(lambda con: con.execute("SELECT value FROM metrics WHERE key=?", (key,)).fetchone())
        return row[0] if row else default

    async def set_metric(self, key, value):
        await self._run(lambda con: con.execute(
            "INSERT INTO metrics(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
            (key, int(value))))

    async def staged_count(self):
        return await self._run(lambda con: con.execute("SELECT COUNT(*) FROM messages WHERE action='reliable_notify.staged' AND (expires_at IS NULL OR expires_at>?)", (time.time(),)).fetchone()[0])

    async def staged(self, limit=100):
        """Admin-only preview of intentionally undelivered messages."""
        def op(con):
            con.row_factory = sqlite3.Row
            return [dict(row) for row in con.execute("""SELECT id,title,message,priority,created_at,expires_at,dedup_key FROM messages
                WHERE action='reliable_notify.staged' AND (expires_at IS NULL OR expires_at>?)
                ORDER BY id DESC LIMIT ?""", (time.time(), min(200,max(1,int(limit)))))]
        return await self._run(op)

    async def assign_staged(self, identifier, action, target, payload):
        """Assign a staged message to a specific previously validated recipient."""
        now=time.time()
        def op(con):
            updated = con.execute("""UPDATE messages SET action=?,target=?,payload_json=?,next_attempt=?,lease_until=NULL
                WHERE id=? AND action='reliable_notify.staged' AND (expires_at IS NULL OR expires_at>?)""",
                (action,target,json.dumps(payload,ensure_ascii=False),now,identifier,now)).rowcount
            if updated:
                con.execute("UPDATE message_archive SET target=?,action=?,status=\'queued\',updated_at=? WHERE id=?",(target,action,now,identifier))
            return updated
        return await self._run(op)

    async def online_backup(self,directory,keep=3,min_free_bytes=100*1024*1024):
        """Online-consistent SQLite snapshot, including uncheckpointed WAL data.

        Never copy the live .db file directly. Backup uses SQLite backup API
        under the store lock; failure leaves no final/partial backup file.
        """
        if type(keep) is not int or not 1<=keep<=20:
            raise ValueError("backup retention must be 1..20")
        path=Path(directory)
        async with self._lock:
            return await asyncio.to_thread(
                self._online_backup_sync,path,keep,min_free_bytes)

    def _online_backup_sync(self,directory,keep,min_free_bytes):
        directory.mkdir(parents=True,exist_ok=True)
        source_size=self.path.stat().st_size if self.path.exists() else 0
        if shutil.disk_usage(directory).free < max(source_size*2,10*1024*1024)+min_free_bytes:
            raise OSError("not enough space for online SQLite snapshot")
        stamp=time.strftime("%Y%m%d-%H%M%S",time.localtime())
        destination=directory/f"reliable_notify-{stamp}-{time.time_ns()}.sqlite3"
        fd,temp=tempfile.mkstemp(prefix=".rn-backup-",suffix=".sqlite3",dir=directory)
        os.close(fd)
        try:
            source=sqlite3.connect(self.path,timeout=15)
            target=sqlite3.connect(temp,timeout=15)
            try:
                source.backup(target,pages=128,sleep=0.1)
                result=target.execute("PRAGMA quick_check(1)").fetchone()[0]
                if result!="ok":
                    raise OSError("backup integrity check failed")
                target.commit()
            finally:
                target.close()
                source.close()
            os.replace(temp,destination)
            backups=sorted(directory.glob("reliable_notify-*.sqlite3"),
                           key=lambda p:p.stat().st_mtime,reverse=True)
            for old in backups[keep:]:
                old.unlink(missing_ok=True)
            return {"filename":destination.name,"bytes":destination.stat().st_size,
                    "integrity":"ok"}
        finally:
            Path(temp).unlink(missing_ok=True)

    async def maintenance(self, dead_letter_days=30):
        """Prune old noncritical failures and inspect database health.

        Critical dead letters are deliberately excluded from automatic
        deletion. Checkpoint uses PASSIVE and never forces active writers.
        """
        if type(dead_letter_days) is not int or not 1 <= dead_letter_days <= 365:
            raise ValueError("dead_letter_days must be an integer 1..365")
        now=time.time()
        def prune(con):
            candidates=[row[0] for row in con.execute(
                """SELECT id FROM dead_letters WHERE priority!='critical'
                   AND failed_at<?""",(now-dead_letter_days*86400,))]
            for (ident,) in [(x,) for x in candidates]:
                con.execute("DELETE FROM dead_letters WHERE id=?",(ident,))
                con.execute("UPDATE message_archive SET status='dead_expired',updated_at=? WHERE id=?",
                            (now,ident))
            con.execute("DELETE FROM send_rate_windows WHERE window_start<?",(now-300,))
            con.execute("DELETE FROM telegram_receipts WHERE created_at<?",(now-90*86400,))
            con.execute("DELETE FROM delivery_daily WHERE day<date(?,'unixepoch')",(now-366*86400,))
            con.execute("""DELETE FROM acknowledgements
                WHERE closed_at IS NOT NULL AND closed_at<?""",
                (now-30*86400,))
            con.execute("""DELETE FROM incident_events WHERE occurred_at<?
                OR ack_key NOT IN (SELECT ack_key FROM acknowledgements)""",(now-90*86400,))
            # Unacknowledged critical incidents are retained; stale noncritical
            # records are not allowed to accumulate indefinitely.
            con.execute("""DELETE FROM acknowledgements
                WHERE acknowledged_at IS NULL AND priority!='critical' AND incident=0
                AND created_at<?""",(now-90*86400,))
            return len(candidates)
        removed=await self._run(prune)
        async with self._lock:
            result=await asyncio.to_thread(self._maintenance_probe)
        result["removed_dead_letters"]=removed
        return result

    def _maintenance_probe(self):
        con=sqlite3.connect(self.path, timeout=15)
        try:
            con.execute("PRAGMA busy_timeout=15000")
            integrity=con.execute("PRAGMA quick_check(1)").fetchone()[0]
            checkpoint=con.execute("PRAGMA wal_checkpoint(PASSIVE)").fetchone()
            size=sum(p.stat().st_size for p in (
                self.path, Path(str(self.path)+"-wal"), Path(str(self.path)+"-shm")
            ) if p.exists())
            dead=con.execute("SELECT COUNT(*) FROM dead_letters").fetchone()[0]
            critical=con.execute("SELECT COUNT(*) FROM dead_letters WHERE priority='critical'").fetchone()[0]
            return {"integrity":integrity,"checkpoint_busy":checkpoint[0],
                    "database_bytes":size,"dead_letters":dead,"critical_dead_letters":critical}
        finally:
            con.close()

    async def record_telegram_receipt(self, identifier, chat_id, message_id):
        """Store Telegram delivery reference by our own tagged outgoing queue ID."""
        def op(con):
            try:
                id_num=int(identifier)
                chat=int(chat_id)
                message=int(message_id)
            except (TypeError,ValueError):
                return False
            if id_num<=0 or message<=0:
                return False
            row=con.execute("SELECT dedup_key FROM messages WHERE id=?",(id_num,)).fetchone()
            if row is None:
                return False
            con.execute("""INSERT OR IGNORE INTO telegram_receipts(
                chat_id,message_id,queue_id,dedup_key,created_at)
                VALUES(?,?,?,?,?)""",(chat,message,id_num,row[0],time.time()))
            return True
        return await self._run(op)

    async def telegram_receipts(self, dedup_key):
        """List sent Telegram messages only for a known idempotency key."""
        if not isinstance(dedup_key,str) or not 1<=len(dedup_key)<=128:
            raise ValueError("invalid deduplication key")
        def op(con):
            rows=con.execute("""SELECT chat_id,message_id FROM telegram_receipts
                WHERE dedup_key=? ORDER BY created_at DESC LIMIT 100""",(dedup_key,)).fetchall()
            return [{"chat_id":r[0],"message_id":r[1]} for r in rows]
        return await self._run(op)

    async def telegram_receipt_deleted(self, chat_id, message_id):
        def op(con):
            return con.execute("DELETE FROM telegram_receipts WHERE chat_id=? AND message_id=?",
                               (chat_id,message_id)).rowcount
        return await self._run(op)

    async def acknowledgement(self, key, by="manual"):
        """Public legacy ACK method delegates to atomic incident state update."""
        return int(bool(await self.act_on_incident(key,"ack",by)))

    async def active_acknowledgements(self, limit=50):
        def op(con):
            con.row_factory=sqlite3.Row
            records=[dict(row) for row in con.execute("""SELECT ack_key,message_id,title,priority,
                created_at,steps_json,next_step,COALESCE(opened_at,created_at) AS opened_at,
                resolved_at,snoozed_until FROM acknowledgements
                WHERE acknowledged_at IS NULL AND closed_at IS NULL
                ORDER BY created_at DESC LIMIT ?""",(limit,))]
            for record in records:
                record["steps"]=json.loads(record.pop("steps_json"))
            return records
        return await self._run(op)

    async def due_escalations(self, now=None):
        now=now or time.time()
        def op(con):
            con.row_factory=sqlite3.Row
            rows=con.execute(f"""SELECT ack_key,title,message,priority,created_at,
                steps_json,next_step FROM acknowledgements
                WHERE {ESCALATING} AND next_step<8""",(now,)).fetchall()
            due=[]
            for row in rows:
                steps=json.loads(row["steps_json"])
                index=row["next_step"]
                if index < len(steps) and row["created_at"]+steps[index]["after"] <= now:
                    due.append({**dict(row),"step_index":index,"step":steps[index]})
            return due
        return await self._run(op)

    async def escalation_completed(self, key, index):
        def op(con):
            return con.execute("""UPDATE acknowledgements SET next_step=next_step+1
                WHERE ack_key=? AND next_step=? AND acknowledged_at IS NULL""",
                (key,index)).rowcount
        return await self._run(op)

    async def enqueue_escalation_atomic(self, key, index, recipients, limit=1000):
        """Commit escalation jobs and stage advancement in one SQLite transaction.

        No duplicate jobs after process restart/crash at the enqueue boundary.
        Recipients are already validated by the HA routing layer. Only text
        transport jobs are accepted (no media/attachments).
        """
        now=time.time()
        def op(con):
            con.row_factory=sqlite3.Row
            ack=con.execute(f"""SELECT ack_key,message,title,priority,created_at,
                steps_json,next_step,acknowledged_at FROM acknowledgements
                WHERE ack_key=? AND {ESCALATING}""",(key,now)).fetchone()
            if not ack or ack["next_step"]!=index:
                return []
            steps=json.loads(ack["steps_json"])
            if index>=len(steps) or ack["created_at"]+steps[index]["after"]>now:
                return []
            if con.execute("SELECT COUNT(*) FROM messages").fetchone()[0]+len(recipients)>limit:
                raise OverflowError("queue full; escalation deferred")
            ids=[]
            for name,rec in recipients:
                action=rec.get("action","notify.send_message")
                if action=="reliable_notify.staged" or action=="telegram_bot.send_photo":
                    raise ValueError("escalation text only")
                target=rec.get("target_entity","") if action in ("notify.send_message","smtp.send_message") else name
                payload=json.dumps(rec.get("data",{}),ensure_ascii=False,allow_nan=False)
                cur=con.execute("""INSERT INTO messages(message,title,target,priority,dedup_key,
                    expires_at,next_attempt,created_at,action,payload_json,media_paths_json)
                    VALUES(?,?,?,?,?,NULL,?,?,?,?,?)""",
                    (ack["message"],ack["title"],target,ack["priority"],
                     "rn_esc_"+hashlib.sha256(key.encode("utf8")).hexdigest()[:16],
                     now,now,action,payload,"[]"))
                ident=cur.lastrowid
                ids.append(ident)
                con.execute("""INSERT INTO message_archive(
                    id,title,message,target,action,priority,status,created_at,updated_at,message_type,retention_days)
                    VALUES(?,?,?,?,?,?,'queued',?,?,?,?)""",
                    (ident,ack["title"],ack["message"],target,action,ack["priority"],
                     now,now,ack["priority"],30))
            con.execute("UPDATE acknowledgements SET next_step=next_step+1 WHERE ack_key=?",(key,))
            return ids
        return await self._run(op)

    async def incident_key_from_action_id(self,identity):
        def op(con):
            row=con.execute("SELECT ack_key FROM acknowledgements WHERE action_id=?",(identity,)).fetchone()
            return row[0] if row else None
        return await self._run(op)

    async def act_on_incident(self,key,action,by="callback",minutes=15,stop_escalation=False):
        """Atomic incident change; returns the updated incident or None.

        ack (acknowledge), snooze (minutes), escalate (next stage now), resolve
        (cause gone) and reopen. Plain acknowledgements (no ``incident`` data)
        end with the acknowledgement; incidents end when acknowledged *and* resolved.
        With ``auto_acknowledge`` (3.12.0) resolve acknowledges and closes in one step.
        """
        if action not in INCIDENT_ACTIONS:
            raise ValueError("unsupported incident action")
        if action=="snooze" and (type(minutes) is not int or not 1<=minutes<=1440):
            raise ValueError("snooze minutes must be 1..1440")
        now=time.time()
        who=str(by or "unknown")[:100]
        def acknowledge(con,person,close):
            con.execute("""UPDATE acknowledgements SET acknowledged_at=?,acknowledged_by=?,
                closed_at=?,snoozed_until=NULL WHERE ack_key=?""",(now,person,close,key))
            # Cancel unsent escalation stages only; never touch an in-flight lease.
            esc_key="rn_esc_"+hashlib.sha256(key.encode("utf8")).hexdigest()[:16]
            ids=[r[0] for r in con.execute("""SELECT id FROM messages
                WHERE dedup_key=? AND (lease_until IS NULL OR lease_until<=?)""",
                (esc_key,now))]
            con.executemany("DELETE FROM messages WHERE id=?",[(ident,) for ident in ids])
            con.executemany("UPDATE message_archive SET status='cancelled',updated_at=? WHERE id=?",
                            [(now,ident) for ident in ids])
        def op(con):
            con.row_factory=sqlite3.Row
            row=con.execute("SELECT * FROM acknowledgements WHERE ack_key=?",(key,)).fetchone()
            if row is None:
                return None
            closed=row["closed_at"] is not None
            acked=row["acknowledged_at"] is not None
            resolved=row["resolved_at"] is not None
            if action=="reactivate":
                # The watched cause is back while nobody acknowledged: active again, same episode.
                if closed or acked or not resolved:
                    return None
                con.execute("""UPDATE acknowledgements SET resolved_at=NULL,resolved_by=NULL,clear_since=NULL
                    WHERE ack_key=?""",(key,))
            elif action=="close":
                # auto_close_after: resolved and nobody acknowledged within the period.
                if closed or acked or not resolved:
                    return None
                con.execute("UPDATE acknowledgements SET closed_at=?,clear_since=NULL WHERE ack_key=?",(now,key))
            elif action=="reopen":
                if not (closed or acked or resolved):
                    return None
                con.execute("""UPDATE acknowledgements SET acknowledged_at=NULL,acknowledged_by=NULL,
                    resolved_at=NULL,resolved_by=NULL,closed_at=NULL,snoozed_until=NULL,clear_since=NULL,
                    opened_at=?,created_at=?,next_step=0 WHERE ack_key=?""",(now,now,key))
            elif closed:
                return None
            elif action=="resolve":
                if resolved:
                    return None
                con.execute("""UPDATE acknowledgements SET resolved_at=?,resolved_by=?,clear_since=NULL,
                    escalate_while_resolved=CASE WHEN ? THEN 0 ELSE escalate_while_resolved END,
                    closed_at=CASE WHEN acknowledged_at IS NOT NULL THEN ? ELSE NULL END
                    WHERE ack_key=?""",(now,who,1 if stop_escalation else 0,now,key))
            elif acked:
                return None  # ack/snooze/escalate need an unacknowledged incident
            elif action=="ack":
                acknowledge(con,who,now if (resolved or not row["incident"]) else None)
            elif action=="snooze":
                # Only reminders pause; the opening time ("since") is not touched.
                con.execute("UPDATE acknowledgements SET snoozed_until=? WHERE ack_key=?",
                            (now+minutes*60,key))
            else:
                steps=json.loads(row["steps_json"])
                if row["next_step"]>=len(steps):
                    return None
                required=steps[row["next_step"]]["after"]
                con.execute("UPDATE acknowledgements SET created_at=?,snoozed_until=NULL WHERE ack_key=?",
                            (now-required-1,key))
            updated=con.execute("SELECT * FROM acknowledgements WHERE ack_key=?",(key,)).fetchone()
            record=incident_record(updated,now)
            event=lambda name,person,state: con.execute("""INSERT INTO incident_events(
                ack_key,action,by,state,occurred_at) VALUES(?,?,?,?,?)""",(key,name,person,state,now))
            event(INCIDENT_EVENTS[action],who,record["state"])
            if action=="resolve" and not acked and row["auto_acknowledge"]:
                # Same transaction: the incident is never visible as "resolved, not acknowledged".
                acknowledge(con,AUTO_ACKNOWLEDGE,now)
                record=incident_record(con.execute(
                    "SELECT * FROM acknowledgements WHERE ack_key=?",(key,)).fetchone(),now)
                event(INCIDENT_EVENTS["ack"],AUTO_ACKNOWLEDGE,record["state"])
                record["auto_acknowledged"]=True
            return record
        return await self._run(op)

    async def set_clear_since(self, key, value):
        """Start (time) or reset (None) the resolve_after waiting period of a watched cause."""
        await self._run(lambda con: con.execute(
            "UPDATE acknowledgements SET clear_since=? WHERE ack_key=? AND closed_at IS NULL", (value, key)))

    async def watched_incidents(self):
        """Open incidents whose cause entity Reliable Notify watches."""
        def op(con):
            con.row_factory=sqlite3.Row
            now=time.time()
            return [incident_record(row,now) for row in con.execute(
                "SELECT * FROM acknowledgements WHERE closed_at IS NULL AND source_entity IS NOT NULL")]
        return await self._run(op)

    async def due_incident_timers(self, now=None):
        """(to_resolve, to_close): resolve_after elapsed / auto_close_after elapsed."""
        now=now or time.time()
        def op(con):
            con.row_factory=sqlite3.Row
            resolve=[incident_record(row,now) for row in con.execute("""SELECT * FROM acknowledgements
                WHERE closed_at IS NULL AND resolved_at IS NULL AND clear_since IS NOT NULL
                AND clear_since+resolve_after<=?""",(now,))]
            close=[incident_record(row,now) for row in con.execute("""SELECT * FROM acknowledgements
                WHERE closed_at IS NULL AND acknowledged_at IS NULL AND resolved_at IS NOT NULL
                AND auto_close_after>0 AND resolved_at+auto_close_after<=?""",(now,))]
            return resolve,close
        return await self._run(op)

    async def incident_areas(self):
        """All areas used by stored incidents (for per-area sensors)."""
        return await self._run(lambda con: [row[0] for row in con.execute(
            "SELECT DISTINCT area FROM acknowledgements WHERE area IS NOT NULL ORDER BY area")])

    async def incident_history(self, key, limit=50):
        """Episodes and actions of one incident, newest first."""
        def op(con):
            con.row_factory=sqlite3.Row
            return [dict(row) for row in con.execute("""SELECT action,by,state,occurred_at FROM incident_events
                WHERE ack_key=? ORDER BY occurred_at DESC,event_id DESC LIMIT ?""",(key,min(200,max(1,int(limit)))))]
        return await self._run(op)

    async def incidents(self, include_closed=False, limit=200):
        """Incidents for the alarm window and entities, newest first."""
        def op(con):
            con.row_factory=sqlite3.Row
            where="" if include_closed else "WHERE closed_at IS NULL"
            now=time.time()
            return [incident_record(row,now) for row in con.execute(
                f"SELECT * FROM acknowledgements {where} ORDER BY COALESCE(opened_at,created_at) DESC LIMIT ?",
                (min(500,max(1,int(limit))),))]
        return await self._run(op)

    async def archive_list(self, limit=40, search=""):
        """Admin-only searchable index; intentionally no message bodies."""
        def op(con):
            con.row_factory=sqlite3.Row
            return [dict(row) for row in con.execute("""
                SELECT id,title,target,action,priority,status,created_at,updated_at,attempts,
                       message_type,retention_days
                FROM message_archive
                WHERE (? = '' OR instr(lower(message),lower(?)) > 0
                       OR instr(lower(coalesce(title,'')),lower(?)) > 0)
                ORDER BY id DESC LIMIT ?""",
                (search,search,search,min(100,max(1,int(limit)))))]
        return await self._run(op)

    async def archive_detail(self, identifier):
        """Admin-only full text; no payloads, credentials or attachments."""
        def op(con):
            con.row_factory=sqlite3.Row
            row=con.execute("""SELECT id,title,message,target,action,priority,status,
                created_at,updated_at,attempts,last_error,message_type,retention_days FROM message_archive
                WHERE id=?""",(identifier,)).fetchone()
            return dict(row) if row else None
        return await self._run(op)

    # --- 3.10.0: notifications sent past Reliable Notify -------------------------------
    @staticmethod
    def _external_row(row, full=False):
        item = dict(row)
        item["targets"] = json.loads(item.pop("targets_json") or "[]")
        details = json.loads(item.pop("details_json") or "{}")
        if full:
            item["details"] = details
        else:
            item.pop("message", None)
            item["has_actions"] = bool(details.get("actions"))
        item["source"] = "direct"
        return item

    @staticmethod
    def _prune_external(con, now, retention_days, max_rows):
        con.execute("DELETE FROM external_notifications WHERE occurred_at<?", (now - retention_days * 86400,))
        con.execute("""DELETE FROM external_notifications WHERE id IN (
            SELECT id FROM external_notifications ORDER BY occurred_at DESC,id DESC LIMIT -1 OFFSET ?)""",
                    (max_rows,))

    async def add_external(self, record, origin, context_id=None, retention_days=30, max_rows=2000, now=None):
        """Store one direct notification; an older one with the same tag on the same target is replaced."""
        now = time.time() if now is None else now
        targets = list(record.get("targets") or [])
        details = dict(record.get("details") or {})
        tag = details.get("tag")
        def op(con):
            if tag:
                for row_id, row_targets in con.execute(
                        """SELECT id,targets_json FROM external_notifications
                           WHERE tag=? AND status='called' AND occurred_at>=?""",
                        (tag, now - 30 * 86400)).fetchall():
                    if set(json.loads(row_targets or "[]")) & set(targets):
                        con.execute("UPDATE external_notifications SET status='replaced',status_at=? WHERE id=?",
                                    (now, row_id))
            cursor = con.execute(
                """INSERT INTO external_notifications(occurred_at,service,targets_json,title,message,details_json,
                   tag,origin_kind,origin_entity,origin_name,user_id,context_id)
                   VALUES(?,?,?,?,?,?,?,?,?,?,?,?)""",
                (now, record["service"], json.dumps(targets), record.get("title"), record.get("message") or "",
                 json.dumps(details, ensure_ascii=False), tag, origin.get("kind") or "unknown",
                 origin.get("entity_id"), origin.get("name"), origin.get("user_id"), context_id))
            self._prune_external(con, now, retention_days, max_rows)
            return cursor.lastrowid
        return await self._run(op)

    async def add_external_members(self, identifier, members):
        """Member calls a notify group made for a recorded notification (shown at its entry)."""
        def op(con):
            row = con.execute("SELECT details_json FROM external_notifications WHERE id=?", (identifier,)).fetchone()
            if row is None:
                return False
            details = json.loads(row[0] or "{}")
            known = details.setdefault("members", [])
            for member in members:
                if member not in known and len(known) < 50:
                    known.append(member)
            con.execute("UPDATE external_notifications SET details_json=? WHERE id=?",
                        (json.dumps(details, ensure_ascii=False), identifier))
            return True
        return await self._run(op)

    async def clear_external_tag(self, targets, tag, now=None):
        """clear_notification with a tag withdraws the matching notifications on those targets."""
        now = time.time() if now is None else now
        def op(con):
            changed = 0
            for row_id, row_targets in con.execute(
                    "SELECT id,targets_json FROM external_notifications WHERE tag=? AND status='called'",
                    (tag,)).fetchall():
                if set(json.loads(row_targets or "[]")) & set(targets):
                    con.execute("UPDATE external_notifications SET status='cleared',status_at=? WHERE id=?",
                                (now, row_id))
                    changed += 1
            return changed
        return await self._run(op)

    async def answer_external(self, action, tag=None, by=None, window=24 * 3600, now=None):
        """A tapped Companion button: marks the newest direct notification that offered it."""
        now = time.time() if now is None else now
        if not action:
            return None
        def op(con):
            rows = con.execute(
                """SELECT id,details_json,tag FROM external_notifications
                   WHERE occurred_at>=? AND status IN ('called','answered') ORDER BY occurred_at DESC,id DESC
                   LIMIT 200""", (now - window,)).fetchall()
            for row_id, details_json, row_tag in rows:
                if tag and row_tag != tag:
                    continue
                offered = [entry.get("action") for entry in json.loads(details_json or "{}").get("actions", [])]
                if action in offered:
                    con.execute("""UPDATE external_notifications SET status='answered',status_at=?,answer=?
                                   WHERE id=?""", (now, (action + (" · " + by if by else ""))[:200], row_id))
                    return row_id
            return None
        return await self._run(op)

    async def external_detail(self, identifier):
        def op(con):
            con.row_factory = sqlite3.Row
            row = con.execute("SELECT * FROM external_notifications WHERE id=?", (identifier,)).fetchone()
            return self._external_row(row, full=True) if row else None
        return await self._run(op)

    async def timeline(self, source="all", search="", limit=75):
        """Archive (Reliable Notify) and direct notifications, newest first."""
        limit = min(200, max(1, int(limit)))
        def op(con):
            con.row_factory = sqlite3.Row
            items = []
            if source in ("all", "reliable"):
                for row in con.execute(f"""
                        SELECT id,title,target,action,priority,status,created_at,message_type,retention_days,
                               attempts,substr(message,1,160) AS excerpt
                        FROM message_archive
                        WHERE {NO_COMMAND} AND (? = '' OR instr(lower(message),lower(?)) > 0
                               OR instr(lower(coalesce(title,'')),lower(?)) > 0)
                        ORDER BY created_at DESC,id DESC LIMIT ?""", (search, search, search, limit)):
                    item = dict(row)
                    item.update(source="reliable", service=item["action"], targets=[item["target"]],
                                occurred_at=item["created_at"])
                    items.append(item)
            if source in ("all", "direct"):
                for row in con.execute("""
                        SELECT id,occurred_at,service,targets_json,title,details_json,tag,origin_kind,
                               origin_entity,origin_name,user_id,status,status_at,answer,
                               substr(message,1,160) AS excerpt
                        FROM external_notifications
                        WHERE (? = '' OR instr(lower(message),lower(?)) > 0
                               OR instr(lower(coalesce(title,'')),lower(?)) > 0)
                        ORDER BY occurred_at DESC,id DESC LIMIT ?""", (search, search, search, limit)):
                    items.append(self._external_row(row))
            items.sort(key=lambda item: item["occurred_at"], reverse=True)
            return items[:limit]
        return await self._run(op)

    async def user_timeline(self, actions=None, targets=None, search="", limit=50, include=None):
        """Notifications that reached the given devices/targets, with full text (3.11.0).

        ``actions``/``targets`` None means all (administrators). Empty sets mean none.
        ``include``: archive id of a tapped notification, returned even when it is older
        than the newest ``limit`` entries - but only if it belongs to the same user.
        Only display fields leave the database: no payloads, errors or caller ids.
        """
        limit = min(200, max(1, int(limit)))
        everything = actions is None and targets is None
        actions = sorted(actions or ())
        targets = sorted(targets or ())
        names = sorted(set(actions) | set(targets))
        if not everything and not names:
            return []
        def marks(values):
            return ",".join("?" for _ in values) or "NULL"
        def op(con):
            con.row_factory = sqlite3.Row
            items = []
            where = "1=1" if everything else f"(action IN ({marks(actions)}) OR target IN ({marks(targets)}))"
            params = [] if everything else [*actions, *targets]
            for row in con.execute(f"""
                    SELECT id,title,substr(message,1,4000) AS message,target,action,priority,status,
                           created_at,attempts,message_type
                    FROM message_archive
                    WHERE action!='reliable_notify.staged' AND {NO_COMMAND} AND {where}
                      AND (id=? OR ? = '' OR instr(lower(message),lower(?)) > 0
                           OR instr(lower(coalesce(title,'')),lower(?)) > 0)
                    ORDER BY (id=?) DESC,created_at DESC,id DESC LIMIT ?""",
                    (*params, include or 0, search, search, search, include or 0, limit)):
                item = dict(row)
                item.update(source="reliable", service=item.pop("action"), targets=[item.pop("target")],
                            occurred_at=item.pop("created_at"))
                items.append(item)
            where = "1=1" if everything else (
                f"(EXISTS (SELECT 1 FROM json_each(external_notifications.targets_json) WHERE value IN ({marks(names)}))"
                # Members a notify group passed the notification on to.
                f" OR EXISTS (SELECT 1 FROM json_each(external_notifications.details_json,'$.members')"
                f" WHERE value IN ({marks(names)})))")
            params = [] if everything else [*names, *names]
            for row in con.execute(f"""
                    SELECT id,occurred_at,service,targets_json,title,substr(message,1,4000) AS message,details_json,
                           origin_kind,origin_name,status,answer
                    FROM external_notifications
                    WHERE {where}
                      AND (? = '' OR instr(lower(message),lower(?)) > 0 OR instr(lower(coalesce(title,'')),lower(?)) > 0)
                    ORDER BY occurred_at DESC,id DESC LIMIT ?""", (*params, search, search, search, limit)):
                item = dict(row)
                item["targets"] = json.loads(item.pop("targets_json") or "[]")
                details = json.loads(item.pop("details_json") or "{}")
                item["details"] = {key: details[key] for key in ("url", "image", "actions", "tag") if details.get(key)}
                item["source"] = "direct"
                items.append(item)
            items.sort(key=lambda entry: entry["occurred_at"], reverse=True)
            tapped = [entry for entry in items[limit:] if entry["source"] == "reliable" and entry["id"] == include]
            return items[:limit] + tapped
        return await self._run(op)

    async def recent_failures(self, hours=24, now=None):
        """Failed attempts (retried or final) in the last hours, from the delivery history."""
        now = time.time() if now is None else now
        return await self._run(lambda con: con.execute(
            "SELECT COUNT(*) FROM delivery_history WHERE status IN ('retry','dead','expired') AND occurred_at>=?",
            (now - hours * 3600,)).fetchone()[0])

    async def external_summary(self, days=30, now=None, limit=20):
        """Who sends past Reliable Notify, most frequent first (migration candidates)."""
        now = time.time() if now is None else now
        def op(con):
            con.row_factory = sqlite3.Row
            since = now - days * 86400
            total = con.execute("SELECT COUNT(*) FROM external_notifications WHERE occurred_at>=?",
                                (since,)).fetchone()[0]
            reliable = con.execute(f"SELECT COUNT(*) FROM message_archive WHERE {NO_COMMAND} AND created_at>=?",
                                   (since,)).fetchone()[0]
            senders = [dict(row) for row in con.execute("""
                SELECT origin_kind,origin_entity,MAX(origin_name) AS origin_name,COUNT(*) AS count,
                       MAX(occurred_at) AS last_at,GROUP_CONCAT(DISTINCT service) AS services
                FROM external_notifications WHERE occurred_at>=?
                GROUP BY origin_kind,origin_entity ORDER BY count DESC,last_at DESC LIMIT ?""", (since, limit))]
            for sender in senders:
                sender["services"] = sorted((sender["services"] or "").split(","))
            return {"days": days, "direct": total, "reliable": reliable, "senders": senders}
        return await self._run(op)

    async def clear_external(self):
        return await self._run(lambda con: con.execute("DELETE FROM external_notifications").rowcount)

    async def prune_external(self, retention_days=30, max_rows=2000, now=None):
        now = time.time() if now is None else now
        def op(con):
            self._prune_external(con, now, retention_days, max_rows)
        await self._run(op)

    async def count(self):
        return await self._run(lambda con: con.execute("SELECT COUNT(*) FROM messages WHERE expires_at IS NULL OR expires_at>?", (time.time(),)).fetchone()[0])

    async def dead_count(self):
        return await self._run(lambda con: con.execute("SELECT COUNT(*) FROM dead_letters").fetchone()[0])

    async def long_term_statistics(self, days=365):
        """Daily aggregates maintained independently of short-term history retention."""
        if type(days) is not int or not 1<=days<=365:
            raise ValueError("days must be within 1..365")
        def op(con):
            con.row_factory=sqlite3.Row
            return [dict(row) for row in con.execute("""
                SELECT day,action,
                    SUM(events) AS events,
                    SUM(CASE WHEN status='sent' THEN events ELSE 0 END) AS sent,
                    SUM(CASE WHEN status='dead' THEN events ELSE 0 END) AS failed,
                    ROUND(SUM(total_latency_ms)/1000.0,2) AS elapsed_seconds
                FROM delivery_daily
                WHERE day>=date(?,'unixepoch')
                GROUP BY day,action ORDER BY day DESC,action LIMIT 1000""",
                (time.time()-days*86400,))]
        return await self._run(op)

    async def statistics(self, days=7):
        """Aggregated metadata only: no message text, tokens, or payloads."""
        if type(days) is not int or not 1<=days<=30:
            raise ValueError("days must be 1..30")
        cutoff=time.time()-days*86400
        def op(con):
            con.row_factory=sqlite3.Row
            transport=[dict(row) for row in con.execute("""
                SELECT action,COUNT(*) AS events,
                  SUM(CASE WHEN status='sent' THEN 1 ELSE 0 END) AS sent,
                  SUM(CASE WHEN status='dead' THEN 1 ELSE 0 END) AS failed,
                  SUM(CASE WHEN status='expired' THEN 1 ELSE 0 END) AS expired,
                  ROUND(AVG(CASE WHEN status='sent' THEN duration_ms END)/1000.0,2) AS avg_delivery_seconds,
                  MAX(occurred_at) AS last_event
                FROM delivery_history WHERE occurred_at>=? AND status!='retry'
                GROUP BY action ORDER BY events DESC""",(cutoff,))]
            byday=[dict(row) for row in con.execute("""
                SELECT date(occurred_at,'unixepoch') AS day,status,
                  COUNT(*) AS count FROM delivery_history
                WHERE occurred_at>=? AND status!='retry' GROUP BY day,status ORDER BY day""",(cutoff,))]
            ack=con.execute("""SELECT COUNT(*),SUM(acknowledged_at IS NOT NULL),
                AVG(CASE WHEN acknowledged_at IS NOT NULL
                    THEN acknowledged_at-created_at END)
                FROM acknowledgements WHERE created_at>=?""",(cutoff,)).fetchone()
            queued=con.execute("SELECT COUNT(*),MIN(created_at) FROM messages WHERE action!='reliable_notify.staged'").fetchone()
            failures={}
            rows=[(r["status"],r["action"],r["target"],r["detail"],r["occurred_at"]) for r in con.execute(
                """SELECT status,action,target,detail,occurred_at FROM delivery_history
                   WHERE occurred_at>=? AND status IN ('dead','expired','retry') ORDER BY occurred_at""",(cutoff,))]
            rows+=[("retrying",r["action"],r["target"],r["last_error"],r["created_at"]) for r in con.execute(
                """SELECT action,target,last_error,created_at FROM messages
                   WHERE attempts>0 AND action!='reliable_notify.staged'""")]
            for status,action,target,detail,when in rows:
                category=failure_category(detail,status)
                entry=failures.setdefault((category,status,action,target),{
                    "category":category,"status":status,"action":action,"target":target,
                    "count":0,"last_seen":0,"detail":""})
                entry["count"]+=1
                if when>=entry["last_seen"]:
                    entry["last_seen"],entry["detail"]=when,(detail or "")[:300]
            analysis=sorted(failures.values(),key=lambda e:(-e["count"],-e["last_seen"]))[:50]
            return {"transports":transport,"timeline":byday,"failures":analysis,
                    "acknowledgements":{"total":ack[0],"confirmed":ack[1] or 0,
                                        "avg_seconds":round(ack[2],1) if ack[2] is not None else None},
                    "queued":queued[0],"oldest_queued_seconds":
                        round(time.time()-queued[1],1) if queued[1] else None}
        return await self._run(op)

    async def metrics(self):
        return await self._run(lambda con: dict(con.execute("SELECT key,value FROM metrics").fetchall()))

    async def retry_all(self):
        now = time.time()
        # A manual retry starts a fresh failure window for the time-based give-up.
        await self._run(lambda con: con.execute("UPDATE messages SET next_attempt=?,first_failed_at=NULL WHERE lease_until IS NULL OR lease_until<=?", (now,now)))

    async def retry_dead(self):
        def op(con):
            count = con.execute("SELECT COUNT(*) FROM dead_letters").fetchone()[0]
            con.execute("""INSERT INTO messages (id,message,title,target,priority,dedup_key,expires_at,
                attempts,next_attempt,created_at,last_error,action,payload_json,lease_until,media_path,media_paths_json)
                SELECT id,message,title,target,priority,dedup_key,expires_at,0,?,created_at,NULL,
                action,payload_json,NULL,media_path,media_paths_json FROM dead_letters WHERE expires_at IS NULL OR expires_at>?""", (time.time(),time.time()))
            con.execute("DELETE FROM dead_letters")
            con.execute("UPDATE message_archive SET status='queued',updated_at=? WHERE id IN (SELECT id FROM messages) AND status='dead'",(time.time(),))
            return count
        return await self._run(op)

    async def cancel(self, key, target=None):
        def op(con):
            now=time.time()
            sql="SELECT id FROM messages WHERE dedup_key=? AND (lease_until IS NULL OR lease_until<=?)"
            params=[key,now]
            if target:
                sql+=" AND target=?"
                params.append(target)
            ids=[row[0] for row in con.execute(sql,params)]
            if not ids:
                return 0
            con.executemany("DELETE FROM messages WHERE id=?",[(i,) for i in ids])
            con.executemany("UPDATE message_archive SET status='cancelled',updated_at=? WHERE id=?",
                            [(now,i) for i in ids])
            return len(ids)
        return await self._run(op)

    async def clear(self):
        def op(con):
            now=time.time()
            ids=[row[0] for row in con.execute(
                "SELECT id FROM messages WHERE lease_until IS NULL OR lease_until<=?",(now,))]
            con.executemany("DELETE FROM messages WHERE id=?",[(i,) for i in ids])
            con.executemany("UPDATE message_archive SET status='cleared',updated_at=? WHERE id=?",
                            [(now,i) for i in ids])
        await self._run(op)

    async def retry_one(self, identifier: int, dead: bool = False):
        """Retry a single eligible job; never mutate a currently leased job."""
        now = time.time()
        def op(con):
            if not dead:
                updated=con.execute("""UPDATE messages SET next_attempt=?,lease_until=NULL,first_failed_at=NULL
                    WHERE id=? AND action!='reliable_notify.staged' AND (lease_until IS NULL OR lease_until<=?)""",
                    (now,identifier,now)).rowcount
                if updated:
                    con.execute("UPDATE message_archive SET status='queued',updated_at=? WHERE id=?",(now,identifier))
                return updated
            row = con.execute("SELECT * FROM dead_letters WHERE id=? AND (expires_at IS NULL OR expires_at>?)",(identifier,now)).fetchone()
            if not row:
                return 0
            con.row_factory = sqlite3.Row
            record = con.execute("SELECT * FROM dead_letters WHERE id=?",(identifier,)).fetchone()
            columns = ['id','message','title','target','priority','dedup_key','expires_at','attempts',
                       'next_attempt','created_at','last_error','action','payload_json','lease_until','media_path','media_paths_json']
            values = [record[col] for col in columns]
            values[7],values[8],values[10],values[13] = 0,now,None,None
            con.execute(f"INSERT INTO messages ({','.join(columns)}) VALUES ({','.join('?' for _ in columns)})",values)
            con.execute("DELETE FROM dead_letters WHERE id=?",(identifier,))
            con.execute("UPDATE message_archive SET status='queued',updated_at=?,attempts=0 WHERE id=?",(now,identifier))
            return 1
        return await self._run(op)

    async def delete_one(self, identifier: int, dead: bool = False):
        table = 'dead_letters' if dead else 'messages'
        now = time.time()
        def op(con):
            row = con.execute(f"SELECT target,action,priority,attempts FROM {table} WHERE id=?",(identifier,)).fetchone()
            if not dead:
                count = con.execute("""DELETE FROM messages WHERE id=? AND
                    (lease_until IS NULL OR lease_until<=?)""",(identifier,now)).rowcount
            else:
                count = con.execute("DELETE FROM dead_letters WHERE id=?",(identifier,)).rowcount
            if count:
                self._history(con,identifier,row,"deleted",None)
                con.execute("UPDATE message_archive SET status='deleted',updated_at=? WHERE id=?",(time.time(),identifier))
            return count
        return await self._run(op)

    async def reset_errors(self):
        """Forget all recorded failures (3.8.2): a fresh start after fixing a cause.

        Removes dead letters, the failed/expired entries of the delivery history
        (failure analysis) and of the daily statistics, and the failure counters.
        Successful deliveries, the archive text and jobs still queued for retry are
        kept; a queued job's next failure is recorded again.
        """
        def op(con):
            now = time.time()
            ids = [row[0] for row in con.execute("SELECT id FROM dead_letters")]
            con.execute("DELETE FROM dead_letters")
            con.executemany("UPDATE message_archive SET status='deleted',updated_at=? WHERE id=? AND status='dead'",
                            [(now, i) for i in ids])
            history = con.execute("DELETE FROM delivery_history WHERE status IN ('dead','expired','retry')").rowcount
            daily = con.execute("DELETE FROM delivery_daily WHERE status IN ('dead','expired')").rowcount
            con.execute("DELETE FROM metrics WHERE key IN ('failures','dead_letters','expired')")
            return {"dead_letters": len(ids), "history": history, "daily": daily}
        return await self._run(op)

    async def history(self, limit=20):
        def op(con):
            con.row_factory = sqlite3.Row
            return [dict(row) for row in con.execute("""SELECT message_id AS id,target,action,priority,
                status,attempts,occurred_at,detail FROM delivery_history
                ORDER BY history_id DESC LIMIT ?""",(min(100,max(1,int(limit))),))]
        return await self._run(op)

    async def pending_media_paths(self):
        """Media references still used by queued or dead-letter jobs."""
        def op(con):
            files = set()
            for table in ('messages', 'dead_letters'):
                for path, encoded in con.execute(f"SELECT media_path,media_paths_json FROM {table}"):
                    if path:
                        files.add(path)
                    try:
                        files.update(json.loads(encoded or '[]'))
                    except (ValueError, TypeError):
                        pass
            return files
        return await self._run(op)

    async def recent(self, limit=40, dead=False):
        """Sanitized queue data for monitoring; never expose payload credentials."""
        table = "dead_letters" if dead else "messages"
        def op(con):
            con.row_factory = sqlite3.Row
            return [dict(row) for row in con.execute(
                f"SELECT id,target,priority,action,attempts,created_at,next_attempt,last_error "
                f"FROM {table} ORDER BY id DESC LIMIT ?", (min(200,max(1,int(limit))),))]
        return await self._run(op)