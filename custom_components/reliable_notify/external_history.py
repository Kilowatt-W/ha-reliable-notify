"""History of notifications that do not go through Reliable Notify (3.10.0).

Home Assistant fires ``call_service`` for every action. This module turns such
an event of the ``notify`` domain (and optionally ``persistent_notification.create``)
into a small, sanitized record. It only reads the call and never changes it.
Reliable Notify's own deliveries are left out: they are already in the archive.

No Home Assistant import at module level, so the logic stays testable without HA.
"""
from __future__ import annotations

import re
import time
from collections import deque
from contextvars import ContextVar
from urllib.parse import urlsplit, urlunsplit

DEFAULT_EXTERNAL = {"enabled": False, "retention_days": 30, "record_persistent": False, "excluded": []}
MAX_EXTERNAL_ROWS = 2000
MAX_TEXT = 2000
MAX_TITLE = 300
MAX_ACTIONS = 10
ANSWER_WINDOW = 24 * 3600
MEMBER_WINDOW = 3.0   # seconds in which a notify group calls its members
_SERVICE_ID = re.compile(r"^[a-z0-9_]+\.[a-z0-9_]+$")

# Companion app commands: no notification a person sees.
COMMANDS = frozenset({
    "clear_notification", "remove_channel", "request_location_update", "clear_badge",
    "update_complications", "update_widgets", "start_live_activity",
})
TARGET_KEYS = ("entity_id", "area_id", "device_id", "label_id", "floor_id")

# True while Reliable Notify itself calls an action: tasks a legacy notify group
# starts for its members inherit it, so those member calls are not recorded either.
OWN_DELIVERY: ContextVar[bool] = ContextVar("reliable_notify_own_delivery", default=False)


def validate_external(value):
    """Normalized settings; raises ValueError for invalid input."""
    if value is None:
        value = {}
    if not isinstance(value, dict):
        raise ValueError("external history settings must be an object")
    unknown = set(value) - set(DEFAULT_EXTERNAL)
    if unknown:
        raise ValueError("unknown external history setting: " + ", ".join(sorted(unknown)))
    result = {**DEFAULT_EXTERNAL, **value}
    for key in ("enabled", "record_persistent"):
        if not isinstance(result[key], bool):
            raise ValueError(f"{key} must be true or false")
    days = result["retention_days"]
    if isinstance(days, bool) or not isinstance(days, (int, float)) or int(days) != days or not 1 <= days <= 365:
        raise ValueError("retention_days must be a whole number from 1 to 365")
    result["retention_days"] = int(days)
    excluded = result["excluded"]
    if isinstance(excluded, str):
        excluded = [part.strip() for part in excluded.split(",") if part.strip()]
    if not isinstance(excluded, list) or len(excluded) > 100:
        raise ValueError("excluded must be a list of at most 100 actions or entities")
    clean = []
    for item in excluded:
        if not isinstance(item, str) or not _SERVICE_ID.match(item.strip().lower()):
            raise ValueError(f"invalid excluded entry: {item!r} (expected e.g. notify.mobile_app_phone)")
        if item.strip().lower() not in clean:
            clean.append(item.strip().lower())
    result["excluded"] = clean
    return result


def _ids(value):
    """Entity/area IDs from a list or a comma separated text, lower case, unique, in order."""
    if value is None:
        return []
    items = value if isinstance(value, (list, tuple, set)) else str(value).split(",")
    result = []
    for item in items:
        text = str(item).strip().lower()
        if text and text not in result:
            result.append(text)
    return result


def _clip(value, limit):
    if value is None:
        return None
    text = value if isinstance(value, str) else str(value)
    return text if len(text) <= limit else text[:limit - 1] + "…"


def safe_link(value):
    """http(s) link or local path without query and fragment (signed URLs carry tokens there)."""
    if not isinstance(value, str) or not value.strip():
        return None
    text = value.strip()
    if text.startswith("/") and not text.startswith("//"):
        return _clip(text.split("?", 1)[0].split("#", 1)[0], 500)
    try:
        parts = urlsplit(text)
    except ValueError:
        return None
    if parts.scheme not in ("http", "https") or not parts.hostname:
        return None
    host = parts.hostname + (f":{parts.port}" if parts.port else "")
    return _clip(urlunsplit((parts.scheme, host, parts.path, "", "")), 500)


def _details(data):
    """Whitelisted display fields of the call's ``data``; everything else is dropped."""
    if not isinstance(data, dict):
        return {}
    details = {}
    for key in ("tag", "group", "channel"):
        if isinstance(data.get(key), (str, int)) and str(data[key]).strip():
            details[key] = _clip(str(data[key]).strip(), 100)
    link = safe_link(data.get("clickAction") or data.get("url"))
    if link:
        details["url"] = link
    attachment = data.get("attachment")
    image = safe_link(data.get("image") or (attachment.get("url") if isinstance(attachment, dict) else None))
    if image:
        details["image"] = image
    actions = []
    for entry in data.get("actions") or []:
        if isinstance(entry, dict) and (entry.get("action") or entry.get("title")):
            actions.append({"action": _clip(str(entry.get("action") or ""), 100),
                            "title": _clip(str(entry.get("title") or entry.get("action")), 100)})
        if len(actions) >= MAX_ACTIONS:
            break
    if actions:
        details["actions"] = actions
    return details


def normalize_call(domain, service, service_data, *, own_entities=frozenset(), excluded=(),
                   record_persistent=False):
    """Record for one service call, a ``{"command": ...}`` for a tag command, or None.

    The record has ``service``, ``targets`` (list), ``title``, ``message`` and ``details``.
    """
    if not isinstance(service_data, dict):
        service_data = {}
    excluded = set(excluded)
    service_id = f"{domain}.{service}"
    if service_id in excluded:
        return None
    if domain == "persistent_notification":
        if service != "create" or not record_persistent:
            return None
        if str(service_data.get("notification_id") or "").startswith("rn_"):
            return None   # Reliable Notify's own bell mirror
        message = service_data.get("message")
        if message is None:
            return None
        return {"service": service_id, "targets": ["persistent_notification"],
                "title": _clip(service_data.get("title"), MAX_TITLE), "message": _clip(message, MAX_TEXT),
                "details": {}}
    if domain != "notify":
        return None
    data = service_data.get("data") if isinstance(service_data.get("data"), dict) else {}
    if service == "send_message":
        targets = []
        for key in TARGET_KEYS:
            for item in _ids(service_data.get(key)):
                targets.append(item if key == "entity_id" else f"{key[:-3]}:{item}")
        targets = [item for item in targets
                   if item not in own_entities and not item.startswith("notify.reliable_") and item not in excluded]
        if not targets:
            return None
    else:
        if service.startswith("reliable_"):
            return None   # compat services of this integration
        targets = [service_id]
        for item in _ids(service_data.get("target")):
            if len(targets) < 20:
                targets.append(_clip(item, 100))
    message = service_data.get("message")
    if message is None:
        return None
    text = str(message).strip()
    if text in COMMANDS:
        tag = data.get("tag")
        if text == "clear_notification" and tag:
            return {"command": "clear", "targets": targets, "tag": _clip(str(tag), 100)}
        return None
    if text == "TTS":
        text = str(data.get("tts_text") or "TTS")
    return {"service": service_id, "targets": targets, "title": _clip(service_data.get("title"), MAX_TITLE),
            "message": _clip(text, MAX_TEXT), "details": _details(data)}


class ExpiringSet:
    """Small set whose entries vanish after ``ttl`` seconds (own context IDs)."""

    def __init__(self, ttl=120, limit=1000):
        self.ttl, self.limit, self._items = ttl, limit, {}

    def add(self, key, now=None):
        if not key:
            return
        now = time.monotonic() if now is None else now
        self._prune(now)
        self._items[key] = now + self.ttl

    def __contains__(self, key):
        expires = self._items.get(key)
        return expires is not None and expires >= time.monotonic()

    def _prune(self, now):
        if len(self._items) < self.limit:
            return
        for key in [k for k, until in self._items.items() if until < now] or list(self._items)[: self.limit // 2]:
            self._items.pop(key, None)


class OriginTracker:
    """Which automation or script runs in a context (from automation_triggered/script_started)."""

    def __init__(self, ttl=600, limit=500):
        self.ttl, self.limit, self._runs = ttl, limit, {}

    def remember(self, context_id, kind, entity_id, name=None, now=None):
        if not context_id or not entity_id:
            return
        now = time.monotonic() if now is None else now
        if len(self._runs) >= self.limit:
            for key in [k for k, v in self._runs.items() if v[3] < now] or list(self._runs)[: self.limit // 2]:
                self._runs.pop(key, None)
        self._runs[context_id] = (kind, entity_id, name, now + self.ttl)

    def resolve(self, context_id, user_id=None, now=None):
        """``{"kind", "entity_id", "name", "user_id"}``; kind automation/script/user/unknown.

        Only the call's own context counts: a run's actions share its context, while a parent
        context only says what triggered the run (that may even be another automation).
        """
        now = time.monotonic() if now is None else now
        run = self._runs.get(context_id) if context_id else None
        if run and run[3] >= now:
            return {"kind": run[0], "entity_id": run[1], "name": run[2], "user_id": user_id}
        return {"kind": "user" if user_id else "unknown", "entity_id": None, "name": None, "user_id": user_id}


def _callback(func):
    """Home Assistant's ``@callback`` without importing it: run in the event loop."""
    func._hass_callback = True  # noqa: SLF001 - the attribute HA checks
    return func


class ExternalRecorder:
    """Listens to notify calls and stores the ones that do not come from Reliable Notify."""

    def __init__(self, hass, store, settings, own_entities, logger=None):
        self.hass, self.store, self._settings, self._own_entities = hass, store, settings, own_entities
        self._logger = logger
        self.own_contexts = ExpiringSet()   # contexts of our own deliveries
        self.origins = OriginTracker()      # context -> automation/script run
        self._unsubs = []
        self._recent = deque(maxlen=50)     # recent records, to attach notify group member calls
        self._own_cache = (0.0, frozenset())

    @property
    def active(self):
        return bool(self._unsubs)

    def own_entities(self, now=None):
        """Our notify entities, read from the entity registry at most once a minute."""
        now = time.monotonic() if now is None else now
        until, entities = self._own_cache
        if now >= until:
            entities = frozenset(self._own_entities())
            self._own_cache = (now + 60, entities)
        return entities

    def start(self):
        """Listen when the option is on; an option change reloads the entry."""
        settings = self._settings()
        if not settings["enabled"] or self._unsubs:
            return
        domains = ("notify", "persistent_notification") if settings["record_persistent"] else ("notify",)

        @_callback
        def wanted(event_data):
            return event_data.get("domain") in domains

        bus = self.hass.bus
        self._unsubs = [
            bus.async_listen("call_service", self.on_service_call, event_filter=wanted),
            bus.async_listen("automation_triggered", self.on_run_started),
            bus.async_listen("script_started", self.on_run_started),
        ]
        self.hass.async_create_task(self.store.prune_external(settings["retention_days"], MAX_EXTERNAL_ROWS))

    def stop(self):
        for unsubscribe in self._unsubs:
            unsubscribe()
        self._unsubs.clear()

    @_callback
    def on_run_started(self, event):
        entity_id = event.data.get("entity_id")
        kind = "automation" if str(entity_id or "").startswith("automation.") else "script"
        self.origins.remember(event.context.id, kind, entity_id, event.data.get("name"))

    @_callback
    def on_service_call(self, event):
        if OWN_DELIVERY.get() or event.context.id in self.own_contexts:
            return
        settings = self._settings()
        record = normalize_call(event.data.get("domain"), event.data.get("service"),
                                event.data.get("service_data"), own_entities=self.own_entities(),
                                excluded=settings["excluded"], record_persistent=settings["record_persistent"])
        if record is None:
            return
        if record.get("command") == "clear":
            self.hass.async_create_task(self.store.clear_external_tag(record["targets"], record["tag"]))
            return
        origin = self.origins.resolve(event.context.id, event.context.user_id)
        now = time.monotonic()
        parent = self._group_call(record, origin, event.context, now)
        if parent is not None:
            # A notify group calls each member right after its own call: shown at the group's entry.
            self.hass.async_create_task(self._add_members(parent, record["targets"]))
            return
        if origin["entity_id"] and not origin["name"]:
            state = self.hass.states.get(origin["entity_id"])
            origin["name"] = getattr(state, "name", None)
        task = self.hass.async_create_task(self._store(record, origin, event.context.id, settings))
        self._recent.append({"at": now, "key": (record.get("title"), record["message"]),
                             "context": event.context.id, "targets": set(record["targets"]),
                             "members": self._group_members(record["targets"]), "task": task})

    def _group_members(self, targets):
        """Members of notify group entities among the targets (their ``entity_id`` attribute)."""
        members = set()
        for target in targets:
            state = self.hass.states.get(target) if target.startswith("notify.") else None
            listed = getattr(state, "attributes", {}).get("entity_id") if state is not None else None
            if isinstance(listed, (list, tuple)):
                members.update(str(item).lower() for item in listed)
        return members

    def _group_call(self, record, origin, context, now):
        """The recent record this call is a group member call of, or None.

        A notify group entity calls its members in the context of its own call; a legacy notify group
        in a new context without user or run. Both repeat title and message within a few seconds.
        """
        key = (record.get("title"), record["message"])
        targets = set(record["targets"])
        anonymous = origin["kind"] == "unknown" and not context.parent_id and not context.user_id
        for entry in reversed(self._recent):
            if now - entry["at"] > MEMBER_WINDOW:
                break
            if entry["key"] != key or targets & entry["targets"] or entry["task"] is None:
                continue
            if anonymous or (entry["context"] == context.id and targets <= entry["members"]):
                entry["targets"].update(targets)
                return entry["task"]
        return None

    async def _add_members(self, parent, members):
        try:
            identifier = await parent
            if identifier:
                await self.store.add_external_members(identifier, members)
        except Exception:  # never disturb the caller's notification
            if self._logger:
                self._logger.warning("Reliable Notify: unable to record a group member call", exc_info=True)

    def on_mobile_action(self, event):
        """A tapped Companion button answers the direct notification that offered it."""
        action = event.data.get("action")
        if self._unsubs and isinstance(action, str) and action:
            self.hass.async_create_task(self.store.answer_external(action, event.data.get("tag")))

    async def _store(self, record, origin, context_id, settings):
        try:
            return await self.store.add_external(record, origin, context_id, settings["retention_days"],
                                                 MAX_EXTERNAL_ROWS)
        except Exception:  # never disturb the caller's notification
            if self._logger:
                self._logger.warning("Reliable Notify: unable to record a direct notification", exc_info=True)
            return None
