# Operations, backup and recovery

## Data locations

- `/config/.storage/reliable_notify.db`: SQLite messages, retries, dead letters, archive, acknowledgements and rate windows.
- `/config/.storage/reliable_notify_callback_secret`: HMAC action-token signing secret. **Protect this and preserve it through upgrades**; regenerating invalidates buttons still on phones.
- `/config/.storage/reliable_notify_backups/`: online SQLite backup snapshots (weekly by default, last 3).
- `/media/reliable_notify/`: snapshotted Telegram photos and local SMTP attachments.

## Database maintenance

The dedicated maintenance task performs retention for completed archive messages and noncritical dead letters, `PRAGMA quick_check(1)`, a passive WAL checkpoint and diagnostics.

The completed message-body archive is bounded by 2000 records and 32 MiB, but **in-flight, staged, dead-letter and unacknowledged critical incidents are intentionally preserved** and may still grow. Queue limits and the 100 MiB free-space guard protect the system from unbounded normal writes; configure monitoring for abnormal growth.

SQLite pages freed by DELETE are normally reused; the file may not shrink until maintenance such as VACUUM. Do not manually VACUUM a live HA database from outside the integration.

## Online backups

`reliable_notify.backup` is an administrator-only HA action returning filename, byte count and integrity result; the weekly task uses the same SQLite online-backup API to include WAL changes. The backup file is written to a temporary path and atomically renamed after `PRAGMA quick_check(1)` succeeds. The last N snapshots are kept.

**Do not restore while HA Core is running.** To restore:
1. Create a full Home Assistant backup and stop HA Core.
2. Copy the chosen snapshot to a safe temporary location.
3. Verify it with `sqlite3 snapshot.sqlite3 'PRAGMA quick_check;'` (must print `ok`).
4. Back up the old `reliable_notify.db` and its `-wal`/`-shm` siblings.
5. Replace the database with the verified snapshot and remove only the old WAL/SHM companions belonging to the replaced database.
6. Ensure filesystem ownership/permissions are correct; start Home Assistant and verify Queue/Dead Letters/Archive.

Do not overwrite a live SQLite file or attempt to restore just the .db file while a writer has WAL frames in progress.

## Health sensors

Look for Reliable Notify diagnostic entities:
- Health: `healthy`, `degraded`, `critical`, `unknown`.
- Transport Health: aggregated transport acceptance/failure signals; not phone delivery.
- Database Size, Maintenance Health, Storage Free, Media Size, Oldest Queued.
- Queue Size, Dead Letter Count, Delivery History, Sent, Failures.

Example HA automation:
```yaml
- alias: Reliable Notify health warning
  triggers:
    - trigger: state
      entity_id: sensor.reliable_notify_health
      to: critical
  actions:
    - action: persistent_notification.create
      data:
        title: Reliable Notify storage warning
        message: Reliable Notify health is critical. Check disk and dead letters.
```

Entity IDs depend on the HA entity registry; verify yours in Developer Tools.

## Incident callbacks and security

Action IDs are HMAC signed and verified before the integration changes incident state. Third-party apps cannot acknowledge a message by guessing its dedup_key. Telegram callback feedback is attempted but provider API acceptance is not end-device acknowledgement.

## Retries, give-up and failure analysis (3.4.0)

- A failed delivery is retried with exponential backoff. A message gives up when the error is permanent, when **max attempts** is reached (0 = unlimited, the default since 3.4.0) or when it has been failing for **max hours** (defaults: info 6 h, warning 24 h, critical 0 = never). Untouched pre-3.4 defaults (8/20 attempts) are migrated automatically.
- Waiting for HA to load the transport action (e.g. during start-up) is retried every 60 s and does **not** use up attempts; max hours still applies.
- Delivering to a missing or `unavailable` notify entity is a retryable `target_unavailable` failure instead of a false "sent" (HA would skip the entity silently).
- HA validation errors (`Invalid`, `ServiceValidationError`) are permanent `invalid_payload` failures, so a call that can never succeed is not retried for hours.
- Failures store a sanitised error text: URLs, tokens, e-mail addresses and numbers with six or more digits (chat/phone IDs) are masked.
- Messages past their `ttl` are recorded as `expired` in history and statistics.
- **Statistics → Failure analysis** groups dead, expired and retrying messages by cause and target and gives advice per cause; the diagnostics export contains the same `failures` list.
- Each dead letter fires the event `reliable_notify_dead_letter` (`id`, `recipient`, `target`, `action`, `priority`, `category`; no message text) and maintains a repair issue while dead letters exist.
- A recipient may define `fallback: <recipient, group or person>`. When a message to it finally fails, a copy is queued once to the fallback (a fallback copy never falls back again).
- **Reset errors (3.8.2):** once a cause is fixed, *Settings → Reset errors → Delete all errors* (administrators, with confirmation) or the admin action `reliable_notify.reset_errors` deletes all dead letters, the failed/expired entries of the delivery history and daily statistics (failure analysis) and the counters *Failures*, *Dead letters* and *Expired*, and removes the dead-letter repair issue. Successful deliveries, the archive text (former dead letters are marked `deleted`) and messages still waiting for a retry are kept. The action returns `dead_letters`, `history` and `daily` (deleted counts). Cannot be undone; create a backup first if you need the records.

## Alarm window (3.6.0)

An acknowledged notification with an `incident` mapping becomes an incident that stays visible until it is acknowledged, even when the cause is already gone:

- States: `active` → `resolved` (cause gone, `reliable_notify.resolve`) → `closed` once acknowledged; acknowledging while the cause persists gives `acknowledged` ("still present") until it is resolved. Plain acknowledgements without `incident` close on acknowledgement as before.
- `incident` fields: `display_text` (shown on dashboards), `area` (filter, a-z/0-9/_), `escalate_while_resolved` (default true: reminders continue after `resolve` until acknowledged). `incident` requires `dedup_key` and implies `acknowledgement: {required: true}`.
- Services: `reliable_notify.resolve` (`stop_escalation`), `reliable_notify.snooze` (`minutes`, only reminders pause, "since" is kept), `reliable_notify.reopen`; `reliable_notify.acknowledge` unchanged.
- Event `reliable_notify_incident` on every change: `dedup_key`, `action` (created, acknowledged, snoozed, escalated, resolved, reopened), `by`, `priority`, `title`, `message_type`, `area`, `state` – no matter whether the change came from Telegram, the app, the card, the panel or a service.
- Entities: sensor *Open incidents* (count, attribute `incidents`) and binary sensor *Critical incident open*.
- Card `custom:reliable-notify-alarm-card` (loaded automatically for all users): options `areas`, `message_types`, `min_priority`, `show_acknowledged`, `snooze_minutes` (up to three), `confirm_acknowledge`, `compact` (one row per incident, short snooze labels, description on tap on the title), `collapse_from` (2–50: from that many incidents the non-critical ones are combined into one row with *Show*; critical, unacknowledged incidents always stay visible). Live updates via WebSocket subscription; without open incidents the card hides itself. Every signed-in user may acknowledge and snooze (option *Only administrators may acknowledge or snooze incidents*); escalating, resolving and reopening need an administrator.
- Open incidents are kept regardless of priority; closed ones are removed after 30 days.
- Watching the cause (3.7.0): `source_entity` (entity ID) with `problem_state` or `problem_states` (default `on`). Reliable Notify follows the entity itself: when it leaves the problem state for `resolve_after` seconds (default 0) the incident is resolved; when the problem returns while it is still unacknowledged it becomes active again (event action `reactivated`). `unavailable`/`unknown` never resolve anything. The waiting period is stored, and all watched entities are subscribed again and re-evaluated after an HA restart.
- `auto_close_after` (seconds): a resolved incident that nobody acknowledged within this time is closed (event action `closed`). Not allowed for `critical` incidents.
- `auto_acknowledge` (3.12.0, default `false`): the incident acknowledges itself as soon as the cause is gone – by `source_entity` (after `resolve_after`) or by `reliable_notify.resolve` – and is closed at once; pending reminders are cancelled. Also allowed for `critical`, because it is set deliberately per incident. History and event show `resolved` followed by `acknowledged` (by `auto_acknowledge`), both with state `closed` in the event. While the cause persists nothing changes: reminders and escalation run as usual. A closed incident is not reactivated when the problem returns; the automation has to report it again. For flapping sensors set `resolve_after`, so a short interruption does not end the incident. Do not use it for alarms somebody must have seen (e.g. a burner fault).

```yaml
action: reliable_notify.enqueue
data:
  title: Window alarm
  message: The bathroom window has been open for 30 minutes.
  recipients: [family]
  priority: critical
  dedup_key: window_bathroom
  acknowledgement:
    required: true
    escalation:
      - after: 1800
        recipients: [family]
  incident:
    area: windows
    source_entity: binary_sensor.window_bathroom
    problem_state: 'on'
    resolve_after: 30
    auto_acknowledge: true
```

- Mirroring (3.8.0): `incident.mirror` (`none`, `persistent_notification`, `repairs`) or the option *Mirror open incidents by default*. The bell shows one entry per unacknowledged incident (`rn_<dedup_key>`); dismissing it acknowledges the incident (by `persistent_notification`, logged at info level). `persistent_notification.dismiss_all` (e.g. a clean-up automation after HA start) is not an acknowledgement: Reliable Notify shows the open incidents again (3.8.3). Limitation: if the bell holds only one entry, `dismiss_all` cannot be told apart from dismissing that entry. Repairs show an error (critical) or warning (warning) issue `incident_<dedup_key>`; info incidents get none. Entries are removed when the incident is acknowledged or closed and restored after an HA restart.
- Per-area sensors (3.8.0): `sensor.reliable_notify_open_incidents_<area>` for every area used by an incident; new areas appear automatically.
- The alarm card has a visual editor in the dashboard (areas, message types, minimum priority, snooze buttons, acknowledged incidents, confirmation, compact layout).
- Each incident keeps a history (created, acknowledged, snoozed, escalated, resolved, reactivated, reopened, closed) for 90 days; the admin panel shows it under *Escalations → History*. A re-report with the same key after acknowledgement starts a new episode of the same incident.

## History of direct notifications (3.10.0)

Optional, off by default: *Settings → Record direct notifications*. Reliable Notify then also records notifications that do **not** go through it – every `notify.*` call from automations, scripts, the UI or other integrations, and optionally `persistent_notification.create` (the bell). *Messages → History of all notifications* shows them next to the archive, filterable by source (*All / Reliable Notify / Direct*) and searchable.

- **How:** a read-only listener on Home Assistant's `call_service` event for the `notify` domain. It never changes or delays the call.
- **Sender:** the automation or script whose run made the call (from `automation_triggered` / `script_started` in the same context), otherwise the user of the context, otherwise *Unknown* (e.g. another integration). For automations the history links to the HA editor and to the automation migration. *Who sends directly* lists the senders of the last 30 days by count.
- **Status:** *Called* (the action was called; whether the device showed it is unknown – there are no retries or delivery checks), *Replaced* (a newer notification with the same `tag` on the same target), *Cleared* (`clear_notification` with that tag), *Answered* (a Companion button the notification offered was tapped, within 24 h).
- **Not shown (3.12.1):** Companion commands (`clear_notification` …) sent through a Reliable Notify target; they stay in the notification archive.
- **Not recorded:** Reliable Notify's own deliveries (own context; also the member calls of a legacy notify group it sends to), its notify entities and `notify.reliable_*` services (they are in the archive), Companion commands (`request_location_update`, `clear_notification` …), Reliable Notify's own bell entries (`rn_…`) and everything listed under *Do not record* (actions such as `notify.mobile_app_phone` or entities such as `notify.tv`).
- **Stored:** title, text (max 2000 characters), targets, sender, time and a few display fields (`tag`, `group`, `channel`, link, image path and button titles). Links and image URLs are stored without query string and fragment (signed URLs carry tokens there); any other `data` is dropped. Table `external_notifications` in `reliable_notify.db`, at most 2000 entries, kept for *Retention (days)* (default 30, 1–365); the daily maintenance prunes it also while recording is off. *Delete history of direct notifications* removes all entries.
- Administrators only (panel and WebSocket API `reliable_notify/timeline`, `external_detail`, `external_summary`, `set_external_history`, `clear_external_history`).
- **Notify groups:** a call to a notify group is one entry with the group as target; the calls the group makes for its members (same title and text within 3 s – a legacy group in a new context without user or run, a notify group entity in its own context to its member entities) are listed there as *Group members* instead of as entries of their own.
- Limits: errors of a direct call (e.g. a failed Companion push) are not detected; a call that HA delivers to an event listener only later (nested event dispatch) may show *Unknown* as sender; two unrelated senders without user or run sending the same text within 3 s are shown as one entry.

## My notifications (3.11.0)

Page `/reliable-notify-history` for every Home Assistant user (not only administrators) and Lovelace card `custom:reliable-notify-history-card` with the latest notifications sent to the user's own devices: Reliable Notify archive plus, if *Record direct notifications* is on, direct notifications.

```yaml
type: custom:reliable-notify-history-card
title: My notifications   # optional
limit: 50                 # optional, 1-200
user_id: <HA user id>     # optional, administrators only (__all__ = everyone)
```

- **Whose notification is it?** Companion apps belong to the HA user signed in to the app. Targets using these apps and the channels of a Reliable Notify person whose `person` entity is linked to the user are added automatically. Everything else (e.g. a personal Telegram chat) is ticked under *Settings → My notifications → Assignment per user*. The same setting merges two HA accounts of one person.
- **Tap target:** *Tapping an app notification opens* sets the option `archive_url`. *My notifications* opens the page with the tapped notification expanded and highlighted (`?rn_message=<archive ID>`). Only for Companion notifications sent through Reliable Notify without their own `clickAction`/`url`.
- **Sidebar entry:** optional, off by default; the page is reachable by its address and by tapping either way.
- **Access:** the server filters by the signed-in user. Only administrators can request another user or everyone. Payloads, error texts and sender IDs are not part of the answer.
- How far back it reaches follows the archive retention: with *Information: 1 day*, info notifications disappear from the page after one day.
- The page refreshes when an administrator's connection receives an update event, otherwise every 60 seconds.

## Failed attempts (3.11.0)

Every failed attempt that will be retried is stored in the delivery history (status `retry`, with cause) and shown under *Statistics → Failure analysis* as *Failed attempt (then retried)*. The tile *Failed attempts (24 h)* counts retried and final failures. Transport statistics, daily statistics and the daily failure report count results only. *Settings → Reset errors* also clears the attempts.

## Troubleshooting checklist

1. Check disk free bytes and maintenance integrity.
2. Inspect Queue and Dead Letters in the admin panel and open **Statistics → Failure analysis** for the cause per target. After fixing the cause, **Settings → Reset errors** gives a clean start.
3. Use the Simulator to test priority, routing and quiet-hours decisions without sending.
4. Enable debug for only the failing transport. Logs deliberately omit message bodies and tokens.
5. Stage a test notification, then assign it to a real recipient once the route is verified.
6. Verify your actual device and service names; notify transports change with HA releases.
7. Use the backup and restore procedure above before major upgrades.

## v3 compatibility and branding

The integration brand images are shipped locally under `custom_components/reliable_notify/brand/`. If the new icon does not appear in HA integrations, restart HA Core and hard-refresh the browser. For legacy HACS that still displays its CDN placeholder even though HA shows the icon, use Home Assistant 2026.11 Marketplace where supported (see [branding](BRANDING.md)).

The external app API is disabled by default. Exposed routes are explicit, admin-authorized, and rate-limited; keep your HA Bearer token out of scripts you commit to source control. Protect automatic backups and migration backups under `.storage`.
