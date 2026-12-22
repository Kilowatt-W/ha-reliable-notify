"""Admin-only WebSocket status for an interactive Lovelace card.

The card never receives notification bodies or provider credentials.
"""
from __future__ import annotations

import voluptuous as vol
from homeassistant.components import websocket_api

from .const import DOMAIN
from .retry import validate_policies
from .retention import validate_retention
from .smart import validate_quiet_hours, validate_route_quiet_hours
from .general import general_settings, validate_general
from .i18n import text as i18n_text
from .incidents import visible_incidents, public_incident, may_act
from .external_history import validate_external
from .user_history import HISTORY_PATH, validate_user_history, validate_archive_url
from .routing import (display_name, merge_routes, validate_config, valid_label,
                      is_own_entity, ROUTE_KINDS, MAX_LABEL)


def register_dashboard(hass):
    @websocket_api.websocket_command({vol.Required("type"): "reliable_notify/dashboard", vol.Optional("limit", default=50): vol.All(vol.Coerce(int), vol.Range(min=1, max=100))})
    @websocket_api.async_response
    async def get_dashboard(hass, connection, msg):
        if not connection.user.is_admin:
            connection.send_error(msg['id'], 'unauthorized', 'Administrator required')
            return
        managers = hass.data.get(DOMAIN, {})
        if not managers:
            connection.send_error(msg['id'], 'not_loaded', 'Reliable Notify not loaded')
            return
        manager = next(iter(managers.values()))
        count, dead, metrics, recent, dead_recent, history, staged = await __import__('asyncio').gather(
            manager.store.count(), manager.store.dead_count(), manager.store.metrics(),
            manager.store.recent(msg['limit']), manager.store.recent(msg['limit'], dead=True),
            manager.store.history(msg['limit']), manager.store.staged(msg['limit']),
        )
        connection.send_result(msg['id'], {
            'count': count, 'dead': dead, 'metrics': metrics,
            'queue': recent, 'dead_letters': dead_recent, 'history': history,
            'staged': staged, 'staged_count': len(staged),
            'recipient_names': sorted(manager.routes['recipients']),
            'persons': sorted(manager.routes.get('persons', {})),
            'labels': dict(manager.routes.get('labels', {})),
            'policies': manager.policies, 'retention': manager.archive_retention, 'storage': await manager.storage_status(),
            'external_history': manager.external_history,
            'recent_failures': await manager.store.recent_failures(24),
            'acknowledgements': await manager.store.active_acknowledgements(), 'maintenance': manager.maintenance_info,
            'smart': {'quiet_hours':manager.quiet_hours,
                      'rate_limit_per_minute':int(manager.settings.get('rate_limit_per_minute',10)),
                      'digest_window_seconds':int(manager.settings.get('digest_window_seconds',300))},
        })

    @websocket_api.websocket_command({
        vol.Required('type'): 'reliable_notify/set_retry_policies',
        vol.Required('policies'): dict,
    })
    @websocket_api.async_response
    async def set_policies(hass, connection, msg):
        if not connection.user.is_admin:
            connection.send_error(msg['id'], 'unauthorized', 'Administrator required')
            return
        manager = next(iter(hass.data.get(DOMAIN, {}).values()), None)
        if manager is None:
            connection.send_error(msg['id'], 'not_loaded', 'Reliable Notify not loaded')
            return
        try:
            policies = validate_policies(msg['policies'])
        except ValueError as err:
            connection.send_error(msg['id'], 'invalid_policy', str(err))
            return
        hass.config_entries.async_update_entry(manager.entry, options={
            **manager.entry.options, 'retry_policies': policies,
        })
        connection.send_result(msg['id'], {'saved': True})

    @websocket_api.websocket_command({vol.Required('type'): 'reliable_notify/send_staged',
                                       vol.Required('id'): vol.All(vol.Coerce(int), vol.Range(min=1)),
                                       vol.Required('recipient'): str})
    @websocket_api.async_response
    async def send_staged(hass, connection, msg):
        if not connection.user.is_admin:
            connection.send_error(msg['id'], 'unauthorized', 'Administrator required')
            return
        manager = next(iter(hass.data.get(DOMAIN, {}).values()), None)
        if manager is None:
            connection.send_error(msg['id'], 'not_loaded', 'Reliable Notify not loaded')
            return
        recipient = manager.routes['recipients'].get(msg['recipient'])
        if not recipient:
            connection.send_error(msg['id'], 'invalid_recipient', 'Select a configured individual recipient')
            return
        from .routing import valid_action
        action = recipient.get('action', 'notify.send_message')
        if not valid_action(action):
            connection.send_error(msg['id'], 'invalid_action', 'Invalid recipient action')
            return
        target = recipient.get('target_entity', '') if action in ('notify.send_message','smtp.send_message') else msg['recipient']
        updated = await manager.store.assign_staged(msg['id'], action, target, recipient.get('data', {}))
        if not updated:
            connection.send_error(msg['id'], 'not_found', 'Staged message no longer available')
            return
        manager.wakeup.set()
        connection.send_result(msg['id'], {'assigned': True})


    @websocket_api.websocket_command({
        vol.Required('type'): 'reliable_notify/archive',
        vol.Optional('limit', default=50): vol.All(vol.Coerce(int), vol.Range(min=1, max=100)),
        vol.Optional('search', default=''): vol.All(str, vol.Length(max=200)),
    })
    @websocket_api.async_response
    async def archive_search(hass, connection, msg):
        if not connection.user.is_admin:
            connection.send_error(msg['id'], 'unauthorized', 'Administrator required')
            return
        manager = next(iter(hass.data.get(DOMAIN, {}).values()), None)
        if manager is None:
            connection.send_error(msg['id'], 'not_loaded', 'Reliable Notify not loaded')
            return
        rows = await manager.store.archive_list(msg['limit'], msg['search'])
        connection.send_result(msg['id'], {'items': rows})

    @websocket_api.websocket_command({
        vol.Required('type'): 'reliable_notify/archive_detail',
        vol.Required('message_id'): vol.All(vol.Coerce(int), vol.Range(min=1)),
    })
    @websocket_api.async_response
    async def archive_detail(hass, connection, msg):
        if not connection.user.is_admin:
            connection.send_error(msg['id'], 'unauthorized', 'Administrator required')
            return
        manager = next(iter(hass.data.get(DOMAIN, {}).values()), None)
        if manager is None:
            connection.send_error(msg['id'], 'not_loaded', 'Reliable Notify not loaded')
            return
        item = await manager.store.archive_detail(msg['message_id'])
        if item is None:
            connection.send_error(msg['id'], 'not_found', 'Message not in archive')
            return
        connection.send_result(msg['id'], item)

    def admin_manager(hass, connection, msg):
        """Loaded manager for an administrator, otherwise None after sending the error."""
        if not connection.user.is_admin:
            connection.send_error(msg['id'], 'unauthorized', 'Administrator required')
            return None
        manager = next(iter(hass.data.get(DOMAIN, {}).values()), None)
        if manager is None:
            connection.send_error(msg['id'], 'not_loaded', 'Reliable Notify not loaded')
        return manager

    def with_origin_links(hass, items):
        """Add the automation's editor ID, so the UI can link to the sender (3.10.0)."""
        for item in items:
            entity_id = item.get('origin_entity')
            state = hass.states.get(entity_id) if entity_id else None
            if state is not None:
                item['origin_name'] = item.get('origin_name') or state.name
                if entity_id.startswith('automation.') and state.attributes.get('id'):
                    item['origin_config_id'] = str(state.attributes['id'])
        return items

    @websocket_api.websocket_command({
        vol.Required('type'): 'reliable_notify/timeline',
        vol.Optional('source', default='all'): vol.In(('all', 'reliable', 'direct')),
        vol.Optional('limit', default=75): vol.All(vol.Coerce(int), vol.Range(min=1, max=200)),
        vol.Optional('search', default=''): vol.All(str, vol.Length(max=200)),
    })
    @websocket_api.async_response
    async def timeline(hass, connection, msg):
        manager = admin_manager(hass, connection, msg)
        if manager is None:
            return
        items = await manager.store.timeline(msg['source'], msg['search'], msg['limit'])
        connection.send_result(msg['id'], {'items': with_origin_links(hass, items),
                                           'recording': manager.external_history['enabled']})

    @websocket_api.websocket_command({
        vol.Required('type'): 'reliable_notify/external_detail',
        vol.Required('notification_id'): vol.All(vol.Coerce(int), vol.Range(min=1)),
    })
    @websocket_api.async_response
    async def external_detail(hass, connection, msg):
        manager = admin_manager(hass, connection, msg)
        if manager is None:
            return
        item = await manager.store.external_detail(msg['notification_id'])
        if item is None:
            connection.send_error(msg['id'], 'not_found', 'Notification not in history')
            return
        connection.send_result(msg['id'], with_origin_links(hass, [item])[0])

    @websocket_api.websocket_command({
        vol.Required('type'): 'reliable_notify/external_summary',
        vol.Optional('days', default=30): vol.All(vol.Coerce(int), vol.Range(min=1, max=365)),
    })
    @websocket_api.async_response
    async def external_summary(hass, connection, msg):
        manager = admin_manager(hass, connection, msg)
        if manager is None:
            return
        summary = await manager.store.external_summary(msg['days'])
        with_origin_links(hass, summary['senders'])
        summary['recording'] = manager.external_history['enabled']
        connection.send_result(msg['id'], summary)

    @websocket_api.websocket_command({
        vol.Required('type'): 'reliable_notify/set_external_history',
        vol.Required('settings'): dict,
    })
    @websocket_api.async_response
    async def set_external_history(hass, connection, msg):
        manager = admin_manager(hass, connection, msg)
        if manager is None:
            return
        try:
            configured = validate_external(msg['settings'])
        except ValueError as err:
            connection.send_error(msg['id'], 'invalid_external_history', str(err))
            return
        # The options update reloads the entry, which starts or stops recording.
        hass.config_entries.async_update_entry(manager.entry, options={
            **manager.entry.options, 'external_history': configured,
        })
        connection.send_result(msg['id'], {'saved': True})

    async def ha_users(hass):
        return [{'id': user.id, 'name': user.name or user.id}
                for user in await hass.auth.async_get_users()
                if not user.system_generated and user.is_active]

    @websocket_api.websocket_command({
        vol.Required('type'): 'reliable_notify/my_history',
        vol.Optional('limit', default=50): vol.All(vol.Coerce(int), vol.Range(min=1, max=200)),
        vol.Optional('search', default=''): vol.All(str, vol.Length(max=200)),
        vol.Optional('user_id'): vol.All(str, vol.Length(min=1, max=64)),
        vol.Optional('message_id'): vol.All(vol.Coerce(int), vol.Range(min=1)),
    })
    @websocket_api.async_response
    async def my_history(hass, connection, msg):
        """The caller's own notifications; administrators may look at another user or everyone (3.11.0)."""
        manager = next(iter(hass.data.get(DOMAIN, {}).values()), None)
        if manager is None:
            connection.send_error(msg['id'], 'not_loaded', 'Reliable Notify not loaded')
            return
        user = connection.user
        user_id = msg.get('user_id') or user.id
        if user_id != user.id and not user.is_admin:
            connection.send_error(msg['id'], 'unauthorized', 'Administrator required')
            return
        if user_id == '__all__':
            actions = targets = None
        else:
            actions, targets = manager.user_destinations(user_id)
        items = await manager.store.user_timeline(
            actions, targets, msg['search'], msg['limit'], msg.get('message_id'))
        result = {'user_id': user_id, 'items': items, 'is_admin': user.is_admin,
                  'linked': actions is None or bool(actions or targets),
                  'tap_target': manager.settings.get('archive_url') or '',
                  'labels': dict(manager.routes.get('labels', {}))}
        if user.is_admin:
            result['users'] = await ha_users(hass)
        connection.send_result(msg['id'], result)

    @websocket_api.websocket_command({vol.Required('type'): 'reliable_notify/user_history_settings'})
    @websocket_api.async_response
    async def user_history_settings(hass, connection, msg):
        manager = admin_manager(hass, connection, msg)
        if manager is None:
            return
        users = []
        for user in await ha_users(hass):
            actions, targets = manager.user_destinations(user['id'], assigned=False)
            extra = manager.user_history['users'].get(user['id'], [])
            users.append({**user, 'automatic': sorted((actions | targets) - set(extra)), 'extra': list(extra)})
        recipients = manager.routes.get('recipients', {})
        connection.send_result(msg['id'], {
            'archive_url': manager.settings.get('archive_url') or '', 'history_path': HISTORY_PATH,
            'sidebar': manager.user_history['sidebar'], 'users': users,
            'recipients': [{'name': name, 'label': manager.routes.get('labels', {}).get(name, ''),
                            'action': spec.get('action', '')} for name, spec in sorted(recipients.items())]})

    @websocket_api.websocket_command({
        vol.Required('type'): 'reliable_notify/set_user_history',
        vol.Required('archive_url'): vol.Any(str, None),
        vol.Required('settings'): dict,
    })
    @websocket_api.async_response
    async def set_user_history(hass, connection, msg):
        manager = admin_manager(hass, connection, msg)
        if manager is None:
            return
        try:
            archive_url = validate_archive_url(msg['archive_url'])
            configured = validate_user_history(msg['settings'])
        except ValueError as err:
            connection.send_error(msg['id'], 'invalid_input', str(err))
            return
        # Reloads the entry: the sidebar entry and tap target follow immediately.
        hass.config_entries.async_update_entry(manager.entry, options={
            **manager.entry.options, 'archive_url': archive_url, 'user_history': configured})
        connection.send_result(msg['id'], {'saved': True})

    @websocket_api.websocket_command({vol.Required('type'): 'reliable_notify/clear_external_history'})
    @websocket_api.async_response
    async def clear_external_history(hass, connection, msg):
        manager = admin_manager(hass, connection, msg)
        if manager is None:
            return
        connection.send_result(msg['id'], {'deleted': await manager.store.clear_external()})

    @websocket_api.websocket_command({
        vol.Required('type'): 'reliable_notify/set_archive_retention',
        vol.Required('retention'): dict,
    })
    @websocket_api.async_response
    async def set_retention(hass, connection, msg):
        if not connection.user.is_admin:
            connection.send_error(msg['id'], 'unauthorized', 'Administrator required')
            return
        manager = next(iter(hass.data.get(DOMAIN, {}).values()), None)
        if manager is None:
            connection.send_error(msg['id'], 'not_loaded', 'Reliable Notify not loaded')
            return
        try:
            configured = validate_retention(msg['retention'])
        except ValueError as err:
            connection.send_error(msg['id'], 'invalid_retention', str(err))
            return
        hass.config_entries.async_update_entry(manager.entry, options={
            **manager.entry.options, 'archive_retention': configured,
        })
        connection.send_result(msg['id'], {'saved': True})

    @websocket_api.websocket_command({
        vol.Required('type'): 'reliable_notify/acknowledge',
        vol.Required('key'): str,
    })
    @websocket_api.async_response
    async def acknowledge_command(hass, connection, msg):
        if not connection.user.is_admin:
            connection.send_error(msg['id'], 'unauthorized', 'Administrator required')
            return
        manager=next(iter(hass.data.get(DOMAIN, {}).values()),None)
        if manager is None:
            connection.send_error(msg['id'], 'not_loaded', 'Reliable Notify not loaded')
            return
        changed=await manager.incident_action(msg['key'], 'ack', connection.user.name or 'admin')
        connection.send_result(msg['id'], {'acknowledged':bool(changed)})

    INCIDENT_FILTERS = {
        vol.Optional("areas"): [vol.All(str, vol.Length(max=64))],
        vol.Optional("message_types"): [vol.All(str, vol.Length(max=64))],
        vol.Optional("min_priority", default="info"): vol.In(("info", "warning", "critical")),
        vol.Optional("include_acknowledged", default=False): bool,
    }

    async def incidents_payload(manager, msg, user):
        records = visible_incidents(await manager.store.incidents(), msg.get("areas"),
                                    msg.get("message_types"), msg.get("min_priority", "info"),
                                    msg.get("include_acknowledged", False))
        admin_only = bool(manager.settings.get("incident_admin_only", False))
        return {"incidents": [public_incident(r, user.is_admin) for r in records],
                "permissions": {action: may_act(action, user.is_admin, admin_only)
                                for action in ("ack", "snooze", "escalate", "resolve", "reopen")}}

    @websocket_api.websocket_command({vol.Required("type"): "reliable_notify/incident_history",
                                      vol.Required("key"): vol.All(str, vol.Length(min=1, max=128))})
    @websocket_api.async_response
    async def incident_history(hass, connection, msg):
        """Episodes and actions of one incident (admin panel)."""
        if not connection.user.is_admin:
            connection.send_error(msg["id"], "unauthorized", "Administrator required")
            return
        manager = next(iter(hass.data.get(DOMAIN, {}).values()), None)
        if manager is None:
            connection.send_error(msg["id"], "not_loaded", "Integration unavailable")
            return
        connection.send_result(msg["id"], {"events": await manager.store.incident_history(msg["key"])})

    # Alarm window: readable by every signed-in user (residents' dashboards).
    @websocket_api.websocket_command({vol.Required("type"): "reliable_notify/incidents", **INCIDENT_FILTERS})
    @websocket_api.async_response
    async def list_incidents(hass, connection, msg):
        manager = next(iter(hass.data.get(DOMAIN, {}).values()), None)
        if manager is None:
            connection.send_error(msg["id"], "not_loaded", "Integration unavailable")
            return
        connection.send_result(msg["id"], await incidents_payload(manager, msg, connection.user))

    @websocket_api.websocket_command({vol.Required("type"): "reliable_notify/subscribe_incidents", **INCIDENT_FILTERS})
    @websocket_api.async_response
    async def subscribe_incidents(hass, connection, msg):
        """Live list for the alarm card: sent now and after every incident change."""
        manager = next(iter(hass.data.get(DOMAIN, {}).values()), None)
        if manager is None:
            connection.send_error(msg["id"], "not_loaded", "Integration unavailable")
            return

        async def push(_event=None):
            current = next(iter(hass.data.get(DOMAIN, {}).values()), None)
            if current is None:
                return
            try:
                payload = await incidents_payload(current, msg, connection.user)
            except Exception:  # never break the subscription on a transient DB error
                return
            connection.send_message(websocket_api.event_message(msg["id"], payload))

        # A coroutine listener runs in the event loop (a plain lambda would run in a
        # worker thread, where creating tasks is not allowed).
        connection.subscriptions[msg["id"]] = hass.bus.async_listen("reliable_notify_incident", push)
        connection.send_result(msg["id"])
        await push()

    @websocket_api.websocket_command({
        vol.Required('type'): 'reliable_notify/set_smart_settings',
        vol.Required('quiet_hours'): dict,
        vol.Required('rate_limit_per_minute'): vol.All(vol.Coerce(int),vol.Range(min=1,max=1000)),
        vol.Required('digest_window_seconds'): vol.All(vol.Coerce(int),vol.Range(min=10,max=3600)),
    })
    @websocket_api.async_response
    async def set_smart(hass,connection,msg):
        if not connection.user.is_admin:
            connection.send_error(msg['id'],'unauthorized','Administrator required')
            return
        manager=next(iter(hass.data.get(DOMAIN,{}).values()),None)
        if manager is None:
            connection.send_error(msg['id'],'not_loaded','Reliable Notify not loaded')
            return
        try:
            policy=validate_quiet_hours(msg['quiet_hours'])
        except ValueError as err:
            connection.send_error(msg['id'],'invalid_policy',str(err))
            return
        hass.config_entries.async_update_entry(manager.entry,options={
            **manager.entry.options,
            'quiet_hours':policy,
            'rate_limit_per_minute':msg['rate_limit_per_minute'],
            'digest_window_seconds':msg['digest_window_seconds'],
        })
        connection.send_result(msg['id'],{'saved':True})

    @websocket_api.websocket_command({
        vol.Required("type"): "reliable_notify/simulate",
        vol.Required("notification"): dict,
    })
    @websocket_api.async_response
    async def dry_run(hass,connection,msg):
        if not connection.user.is_admin:
            connection.send_error(msg['id'],"unauthorized","Administrator required")
            return
        manager=next(iter(hass.data.get(DOMAIN,{}).values()),None)
        if manager is None:
            connection.send_error(msg["id"],"not_loaded","Integration unavailable")
            return
        try:
            result=manager.preview(msg["notification"])
        except (ValueError,TypeError,KeyError) as err:
            connection.send_error(msg['id'],"invalid_input",str(err))
            return
        connection.send_result(msg["id"],result)

    @websocket_api.websocket_command({
        vol.Required("type"): "reliable_notify/admin_inventory",
    })
    @websocket_api.async_response
    async def admin_inventory(hass,connection,msg):
        if not connection.user.is_admin:
            connection.send_error(msg['id'],"unauthorized","Administrator required")
            return
        manager=next(iter(hass.data.get(DOMAIN,{}).values()),None)
        if manager is None:
            connection.send_error(msg["id"],"not_loaded","Integration unavailable")
            return
        services=hass.services.async_services()
        phones=sorted("notify."+name for name in services.get("notify",{})
                      if name.startswith("mobile_app_"))
        # Never expose per-recipient transport credentials/chat IDs.
        routes=manager.routes
        own=manager.own_notify_entities()
        recipients={name:{"action":record.get("action","notify.send_message"),
                          "target_entity":record.get("target_entity","")}
                    for name,record in routes.get("recipients",{}).items()}
        connection.send_result(msg["id"],{
            "companion_actions":phones,
            "people":sorted(hass.states.async_entity_ids("person")),
            # Own entities are excluded as targets: sending to them would loop.
            "notify_entities":sorted(e for e in hass.states.async_entity_ids("notify") if not is_own_entity(e,own)),
            "own_entities":sorted(own),
            "routes":{"recipients":recipients,"groups":routes.get("groups",{}),
                      "persons":routes.get("persons",{})},
            # Display names only; routing keeps using the internal aliases.
            "labels":dict(routes.get("labels",{})),
            "options_routes":{"recipients":sorted(manager.entry.options.get("routes",{}).get("recipients",{})),
                             "groups":sorted(manager.entry.options.get("routes",{}).get("groups",{})),
                             "persons":sorted(manager.entry.options.get("routes",{}).get("persons",{}))},
        })

    @websocket_api.websocket_command({
        vol.Required("type"): "reliable_notify/route_definition",
        vol.Required("category"): vol.In(("recipients", "groups", "persons")),
        vol.Required("name"): str,
    })
    @websocket_api.async_response
    async def route_definition(hass, connection, msg):
        # Full transport settings are fetched only for an explicit admin edit.
        # The inventory and diagnostics remain redacted.
        if not connection.user.is_admin:
            connection.send_error(msg["id"], "unauthorized", "Administrator required")
            return
        manager = next(iter(hass.data.get(DOMAIN, {}).values()), None)
        if manager is None:
            connection.send_error(msg["id"], "not_loaded", "Integration unavailable")
            return
        definition = manager.routes.get(msg["category"], {}).get(msg["name"])
        if definition is None:
            connection.send_error(msg["id"], "not_found", "Route unavailable")
            return
        connection.send_result(msg["id"], {"definition": definition})

    @websocket_api.websocket_command({
        vol.Required("type"): "reliable_notify/test_route",
        vol.Required("category"): vol.In(("recipients", "groups", "persons")),
        vol.Required("name"): str,
        vol.Optional("language", default="en"): vol.In(("de", "en")),
    })
    @websocket_api.async_response
    async def test_route(hass, connection, msg):
        """Queue an explicit, real test through the normal delivery pipeline."""
        if not connection.user.is_admin:
            connection.send_error(msg["id"], "unauthorized", "Administrator required")
            return
        manager = next(iter(hass.data.get(DOMAIN, {}).values()), None)
        if manager is None:
            connection.send_error(msg["id"], "not_loaded", "Integration unavailable")
            return
        name = msg["name"]
        if name not in manager.routes.get(msg["category"], {}):
            connection.send_error(msg["id"], "not_found", "Save the target before testing it")
            return
        language = msg.get("language", "en")
        notification = {
            "recipients": [name], "priority": "info", "strategy": "always",
            "title": i18n_text(language, "test_title"),
            "message": i18n_text(language, "test_message", name=display_name(manager.routes, name)),
            "message_type": "test", "archive_days": 1, "ttl": 86400,
        }
        try:
            scheduled = manager.preview(notification).get("not_before")
            ids = await manager.enqueue(notification)
        except Exception:
            # Transport settings can contain secrets; do not echo exception payloads.
            connection.send_error(msg["id"], "test_failed", "Could not queue test; check target configuration and diagnostics")
            return
        connection.send_result(msg["id"], {"ids": ids, "not_before": scheduled})

    @websocket_api.websocket_command({
        vol.Required("type"): "reliable_notify/set_route",
        vol.Required("category"): vol.In(("recipients","groups","persons")),
        vol.Required("name"): vol.Match(r"^[a-z][a-z0-9_]{0,63}$", msg="Invalid internal name: use 1–64 lowercase letters, digits or underscores; start with a letter. Example: rn_kw_telegram (not RN-KW-Telegram)."),
        vol.Optional("definition"): object,
        # Optional human-readable name (Klarname); empty removes it.
        vol.Optional("label"): vol.Any(None, str),
        vol.Optional("delete",default=False): bool,
    })
    @websocket_api.async_response
    async def set_route(hass,connection,msg):
        if not connection.user.is_admin:
            connection.send_error(msg["id"],"unauthorized","Administrator required")
            return
        manager=next(iter(hass.data.get(DOMAIN,{}).values()),None)
        if manager is None:
            connection.send_error(msg["id"],"not_loaded","Integration unavailable")
            return
        category,name=msg["category"],msg["name"]
        old=manager.entry.options.get("routes",{})
        updated={kind:dict(old.get(kind,{}))
                 for kind in ROUTE_KINDS}
        labels=dict(old.get("labels",{}))
        if msg["delete"]:
            if name not in updated[category]:
                connection.send_error(msg["id"],"not_managed","Only UI-managed entries may be deleted")
                return
            updated[category].pop(name)
            labels.pop(name,None)
        else:
            if "definition" not in msg:
                connection.send_error(msg["id"],"bad_input","Missing route definition")
                return
            definition=msg["definition"]
            if isinstance(definition,dict) and is_own_entity(definition.get("target_entity"),manager.own_notify_entities()):
                connection.send_error(msg["id"],"own_entity",
                    "A Reliable Notify entity cannot be a target; use its recipient name instead")
                return
            updated[category][name]=definition
            if "label" in msg:
                label=(msg["label"] or "").strip()
                if label and not valid_label(label):
                    connection.send_error(msg["id"],"invalid_label",
                        f"Display name: 1-{MAX_LABEL} characters, no control characters")
                    return
                if label and label!=name:
                    labels[name]=label
                else:
                    labels.pop(name,None)
        from . import _load_routes
        file_routes=await __import__("asyncio").to_thread(_load_routes,manager.route_path)
        merged=merge_routes(file_routes,{**updated,"labels":labels})
        try:
            validate_route_quiet_hours(validate_config(merged))
        except (TypeError,ValueError) as err:
            connection.send_error(msg["id"],"invalid_route",str(err))
            return
        stored={**updated}
        if labels:
            stored["labels"]=labels
        hass.config_entries.async_update_entry(manager.entry,options={
            **manager.entry.options,"routes":stored,
        })
        connection.send_result(msg["id"],{"saved":True})

    @websocket_api.websocket_command({
        vol.Required("type"): "reliable_notify/settings_v2",
        vol.Optional("test_mode"): vol.In(("off","stage")),
        vol.Optional("test_recipients"): [str],
        vol.Optional("transport_logging"): dict,
        vol.Optional("general"): dict,
    })
    @websocket_api.async_response
    async def settings_v2(hass,connection,msg):
        if not connection.user.is_admin:
            connection.send_error(msg["id"],"unauthorized","Administrator required")
            return
        manager=next(iter(hass.data.get(DOMAIN,{}).values()),None)
        if manager is None:
            connection.send_error(msg["id"],"not_loaded","Integration unavailable")
            return
        from .logging_utils import validate_transport_logging
        opts=dict(manager.entry.options)
        if "test_mode" in msg:opts["test_mode"]=msg["test_mode"]
        if "test_recipients" in msg:
            if len(msg["test_recipients"])>100 or any(len(x)>100 for x in msg["test_recipients"]):
                connection.send_error(msg["id"],"invalid_input","Too many test recipients")
                return
            opts["test_recipients"]=msg["test_recipients"]
        if "transport_logging" in msg:
            try:opts["transport_logging"]=validate_transport_logging(msg["transport_logging"])
            except ValueError as err:
                connection.send_error(msg["id"],"invalid_input",str(err))
                return
        if "general" in msg:
            # The options of the HA dialog's "General" part as form fields in the panel (3.11.0).
            try:
                opts.update(validate_general(msg["general"],manager.own_notify_entities()))
            except ValueError as err:
                connection.send_error(msg["id"],"invalid_input",str(err))
                return
        hass.config_entries.async_update_entry(manager.entry,options=opts)
        connection.send_result(msg["id"],{"saved":True})

    @websocket_api.websocket_command({
        vol.Required("type"): "reliable_notify/incident_action",
        vol.Required("key"): vol.All(str,vol.Length(min=1,max=128)),
        vol.Required("action"): vol.In(("ack","snooze","escalate","resolve","reopen")),
        vol.Optional("minutes",default=15): vol.All(vol.Coerce(int),vol.Range(min=1,max=1440)),
    })
    @websocket_api.async_response
    async def incident_action(hass,connection,msg):
        manager=next(iter(hass.data.get(DOMAIN,{}).values()),None)
        if manager is None:
            connection.send_error(msg["id"],"not_loaded","Integration unavailable")
            return
        # Residents may acknowledge and snooze (unless restricted); the rest is admin-only.
        if not may_act(msg["action"],connection.user.is_admin,
                       bool(manager.settings.get("incident_admin_only",False))):
            connection.send_error(msg["id"],"unauthorized","Administrator required")
            return
        options={"minutes":msg["minutes"]} if msg["action"]=="snooze" else {}
        changed=await manager.incident_action(
            msg["key"],msg["action"],connection.user.name or "HA user",**options)
        connection.send_result(msg["id"],{"changed":bool(changed)})

    @websocket_api.websocket_command({
        vol.Required("type"): "reliable_notify/statistics",
        vol.Optional("days",default=7): vol.All(vol.Coerce(int),vol.Range(min=1,max=30)),
    })
    @websocket_api.async_response
    async def statistics(hass,connection,msg):
        if not connection.user.is_admin:
            connection.send_error(msg["id"],"unauthorized","Administrator required")
            return
        manager=next(iter(hass.data.get(DOMAIN,{}).values()),None)
        if manager is None:
            connection.send_error(msg["id"],"not_loaded","Integration unavailable")
            return
        stats=await manager.store.statistics(msg["days"])
        storage=await manager.storage_status()
        connection.send_result(msg["id"],{
            **stats,"storage":storage,"maintenance":manager.maintenance_info,
            "labels":dict(manager.routes.get("labels",{})),
            "test_mode":manager.settings.get("test_mode","off"),
            "test_recipients":manager.settings.get("test_recipients",[]),
            "transport_logging":manager.settings.get("transport_logging",{}),
            "general":general_settings(manager.settings),
            "version":"3.1.0",
            "daily_trends":await manager.store.long_term_statistics(365),
        })

    @websocket_api.websocket_command({vol.Required("type"): "reliable_notify/migration_scan"})
    @websocket_api.async_response
    async def migration_scan_command(hass, connection, msg):
        if not connection.user.is_admin:
            connection.send_error(msg["id"], "unauthorized", "Administrator required")
            return
        manager=next(iter(hass.data.get(DOMAIN,{}).values()),None)
        if manager is None:
            connection.send_error(msg["id"], "not_loaded", "Integration unavailable")
            return
        from .migration_scan import scan_automation_files
        from homeassistant.helpers import entity_registry as er
        own=manager.own_notify_entities()
        devices={}
        for entry in er.async_get(hass).entities.values():
            # Notify entities per device, for automations that target a device (3.9.0).
            if (entry.domain=="notify" and entry.device_id and not entry.disabled_by
                    and not is_own_entity(entry.entity_id,own)):
                devices.setdefault(entry.device_id,[]).append(entry.entity_id)
        services=frozenset(hass.services.async_services().get("notify",{}))
        report=await scan_automation_files(hass.config.config_dir,manager.routes,own,devices,services)
        connection.send_result(msg["id"],report)

    @websocket_api.websocket_command({
        vol.Required("type"): "reliable_notify/templates",
    })
    @websocket_api.async_response
    async def list_templates(hass,connection,msg):
        if not connection.user.is_admin:
            connection.send_error(msg["id"],"unauthorized","Administrator required")
            return
        manager=next(iter(hass.data.get(DOMAIN,{}).values()),None)
        if manager is None:
            connection.send_error(msg["id"],"not_loaded","Integration unavailable")
            return
        from .templates import validate_templates
        connection.send_result(msg["id"],
            {"templates":validate_templates(manager.settings.get("notification_templates",{}))})

    @websocket_api.websocket_command({
        vol.Required("type"): "reliable_notify/set_templates",
        vol.Required("templates"): dict,
    })
    @websocket_api.async_response
    async def save_templates(hass,connection,msg):
        if not connection.user.is_admin:
            connection.send_error(msg["id"],"unauthorized","Administrator required")
            return
        manager=next(iter(hass.data.get(DOMAIN,{}).values()),None)
        if manager is None:
            connection.send_error(msg["id"],"not_loaded","Integration unavailable")
            return
        from .templates import validate_templates
        try:
            validated=validate_templates(msg["templates"])
        except ValueError as err:
            connection.send_error(msg["id"],"invalid_templates",str(err))
            return
        hass.config_entries.async_update_entry(manager.entry,options={
            **manager.entry.options,"notification_templates":validated})
        connection.send_result(msg["id"],{"saved":True})

    @websocket_api.websocket_command({vol.Required("type"): "reliable_notify/profiles"})
    @websocket_api.async_response
    async def list_profiles(hass,connection,msg):
        if not connection.user.is_admin:
            connection.send_error(msg["id"],"unauthorized","Administrator required")
            return
        manager=next(iter(hass.data.get(DOMAIN,{}).values()),None)
        if manager is None:
            connection.send_error(msg["id"],"not_loaded","Integration unavailable")
            return
        from .profiles import validate_profiles, DEFAULT
        connection.send_result(msg["id"],{
            "profiles":validate_profiles(manager.settings.get("notification_profiles",DEFAULT)),
            "external_api_enabled":manager.settings.get("external_api_enabled",False),
            "external_api_recipients":manager.settings.get("external_api_recipients",[]),
            "external_api_rate":manager.settings.get("external_api_rate",30),
        })

    @websocket_api.websocket_command({
        vol.Required("type"): "reliable_notify/set_profiles",
        vol.Required("profiles"): dict,
    })
    @websocket_api.async_response
    async def set_profiles(hass,connection,msg):
        if not connection.user.is_admin:
            connection.send_error(msg["id"],"unauthorized","Administrator required")
            return
        manager=next(iter(hass.data.get(DOMAIN,{}).values()),None)
        if manager is None:
            connection.send_error(msg["id"],"not_loaded","Integration unavailable")
            return
        from .profiles import validate_profiles
        try:
            validated=validate_profiles(msg["profiles"])
        except ValueError as err:
            connection.send_error(msg["id"],"invalid_profiles",str(err))
            return
        hass.config_entries.async_update_entry(manager.entry,options={
            **manager.entry.options,"notification_profiles":validated,
        })
        connection.send_result(msg["id"],{"saved":True})

    @websocket_api.websocket_command({vol.Required("type"): "reliable_notify/reset_errors"})
    @websocket_api.async_response
    async def reset_errors(hass,connection,msg):
        # Settings → "Reset all errors" (3.8.2); deletes failure records, admins only.
        if not connection.user.is_admin:
            connection.send_error(msg["id"],"unauthorized","Administrator required")
            return
        manager=next(iter(hass.data.get(DOMAIN,{}).values()),None)
        if manager is None:
            connection.send_error(msg["id"],"not_loaded","Integration unavailable")
            return
        connection.send_result(msg["id"],await manager.reset_errors(by=connection.user.id))

    @websocket_api.websocket_command({
        vol.Required("type"): "reliable_notify/set_external_api",
        vol.Required("enabled"): bool,
        vol.Required("recipients"): [str],
        vol.Required("rate"): vol.All(vol.Coerce(int),vol.Range(min=1,max=60)),
    })
    @websocket_api.async_response
    async def set_external_api(hass,connection,msg):
        if not connection.user.is_admin:
            connection.send_error(msg["id"],"unauthorized","Administrator required")
            return
        manager=next(iter(hass.data.get(DOMAIN,{}).values()),None)
        if manager is None:
            connection.send_error(msg["id"],"not_loaded","Integration unavailable")
            return
        allowed=(set(manager.routes.get("recipients",{})) |
                 set(manager.routes.get("groups",{})) |
                 set(manager.routes.get("persons",{})))
        if len(msg["recipients"])>50 or any(n not in allowed for n in msg["recipients"]):
            connection.send_error(msg["id"],"invalid_recipients","Invalid route allowlist")
            return
        hass.config_entries.async_update_entry(manager.entry,options={
            **manager.entry.options,
            "external_api_enabled":msg["enabled"],
            "external_api_recipients":msg["recipients"],
            "external_api_rate":msg["rate"],
        })
        connection.send_result(msg["id"],{"saved":True})

    @websocket_api.websocket_command({
        vol.Required("type"): "reliable_notify/migration_apply",
        vol.Required("file"): str,
        vol.Required("sha256"): vol.Match(r"^[a-f0-9]{64}$"),
        vol.Required("path"): str,
        vol.Required("confirmation"): vol.In(("APPLY_SINGLE_CHANGE",)),
    })
    @websocket_api.async_response
    async def apply_migration(hass,connection,msg):
        if not connection.user.is_admin:
            connection.send_error(msg["id"],"unauthorized","Administrator required")
            return
        manager=next(iter(hass.data.get(DOMAIN,{}).values()),None)
        if manager is None:
            connection.send_error(msg["id"],"not_loaded","Integration unavailable")
            return
        from .migration_apply import apply_single_package_change, MigrationError
        try:
            result=await apply_single_package_change(
                hass.config.config_dir,msg["file"],msg["sha256"],
                msg["path"],manager.routes,msg["confirmation"],
                manager.own_notify_entities())
        except MigrationError as err:
            # The message is a stable code; the panel shows it in German or English.
            connection.send_error(msg["id"],"migration_failed",err.code)
            return
        except (ValueError,TypeError,KeyError,OSError) as err:
            connection.send_error(msg["id"],"migration_failed",type(err).__name__)
            return
        connection.send_result(msg["id"],result)

    websocket_api.async_register_command(hass, get_dashboard)
    websocket_api.async_register_command(hass, apply_migration)
    websocket_api.async_register_command(hass, list_profiles)
    websocket_api.async_register_command(hass, set_profiles)
    websocket_api.async_register_command(hass, set_external_api)
    websocket_api.async_register_command(hass, reset_errors)
    websocket_api.async_register_command(hass, list_templates)
    websocket_api.async_register_command(hass, save_templates)
    websocket_api.async_register_command(hass, migration_scan_command)
    websocket_api.async_register_command(hass, dry_run)
    websocket_api.async_register_command(hass, admin_inventory)
    websocket_api.async_register_command(hass, test_route)
    websocket_api.async_register_command(hass, set_route)
    websocket_api.async_register_command(hass, route_definition)
    websocket_api.async_register_command(hass, settings_v2)
    websocket_api.async_register_command(hass, incident_action)
    websocket_api.async_register_command(hass, statistics)
    websocket_api.async_register_command(hass, set_smart)
    websocket_api.async_register_command(hass, acknowledge_command)
    websocket_api.async_register_command(hass, list_incidents)
    websocket_api.async_register_command(hass, incident_history)
    websocket_api.async_register_command(hass, subscribe_incidents)
    websocket_api.async_register_command(hass, set_retention)
    websocket_api.async_register_command(hass, archive_search)
    websocket_api.async_register_command(hass, archive_detail)
    for command in (timeline, external_detail, external_summary, set_external_history, clear_external_history,
                    my_history, user_history_settings, set_user_history):
        websocket_api.async_register_command(hass, command)
    websocket_api.async_register_command(hass, send_staged)
    websocket_api.async_register_command(hass, set_policies)
