"""v3.10.0: history of notifications sent past Reliable Notify (direct notify calls)."""
import asyncio
import importlib.util
import sys
import tempfile
import types
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "custom_components" / "reliable_notify"
PKG = "rn_test_v3100"
package = types.ModuleType(PKG)
package.__path__ = [str(ROOT)]
sys.modules[PKG] = package


def load(name):
    spec = importlib.util.spec_from_file_location(PKG + "." + name, ROOT / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


history = load("external_history")
store_module = load("store")


class SettingsTests(unittest.TestCase):
    def test_defaults_are_off_and_validated(self):
        self.assertEqual(history.validate_external(None), history.DEFAULT_EXTERNAL)
        self.assertFalse(history.validate_external({})["enabled"])
        settings = history.validate_external({"enabled": True, "retention_days": 7.0,
                                              "excluded": "Notify.Mobile_App_A, notify.mobile_app_a"})
        self.assertEqual(settings["retention_days"], 7)
        self.assertEqual(settings["excluded"], ["notify.mobile_app_a"])

    def test_invalid_settings_are_rejected(self):
        for value in ({"enabled": "yes"}, {"retention_days": 0}, {"retention_days": 366},
                      {"retention_days": True}, {"retention_days": 1.5}, {"excluded": ["no dot"]},
                      {"unknown": 1}, []):
            with self.assertRaises(ValueError, msg=value):
                history.validate_external(value)


class NormalizeTests(unittest.TestCase):
    normalize = staticmethod(history.normalize_call)

    def test_legacy_companion_call_with_whitelisted_details(self):
        record = self.normalize("notify", "mobile_app_phone", {
            "message": "Tür offen", "title": "Haus",
            "data": {"tag": "door", "channel": "Alarm", "group": "house", "push": {"sound": "x"},
                     "clickAction": "https://ha.example/lovelace/0?token=secret#x", "image": "/api/camera_proxy/camera.door?authSig=abc",
                     "actions": [{"action": "OPEN", "title": "Öffnen"}, {"action": "URI", "title": "Link", "uri": "x"}]}})
        self.assertEqual(record["service"], "notify.mobile_app_phone")
        self.assertEqual(record["targets"], ["notify.mobile_app_phone"])
        self.assertEqual(record["details"]["url"], "https://ha.example/lovelace/0")       # query/fragment dropped
        self.assertEqual(record["details"]["image"], "/api/camera_proxy/camera.door")
        self.assertEqual([a["action"] for a in record["details"]["actions"]], ["OPEN", "URI"])
        self.assertNotIn("push", record["details"])
        self.assertEqual(record["details"]["tag"], "door")

    def test_unsafe_links_are_dropped(self):
        for link in ("javascript:alert(1)", "intent://x", "//evil.example/x", "entityId:light.a"):
            self.assertIsNone(history.safe_link(link), link)

    def test_send_message_targets_without_own_entities(self):
        call = {"message": "Hi", "entity_id": ["notify.kitchen", "notify.reliable_all", "notify.renamed_own"],
                "area_id": "downstairs"}
        record = self.normalize("notify", "send_message", call, own_entities=frozenset({"notify.renamed_own"}))
        self.assertEqual(record["targets"], ["notify.kitchen", "area:downstairs"])
        only_own = {"message": "Hi", "entity_id": "notify.reliable_all, notify.renamed_own"}
        self.assertIsNone(self.normalize("notify", "send_message", only_own, own_entities={"notify.renamed_own"}))

    def test_compat_services_excluded_entries_and_commands_are_not_recorded(self):
        self.assertIsNone(self.normalize("notify", "reliable_all_mobile", {"message": "x"}))
        self.assertIsNone(self.normalize("notify", "mobile_app_a", {"message": "x"}, excluded=["notify.mobile_app_a"]))
        self.assertIsNone(self.normalize("notify", "send_message", {"message": "x", "entity_id": "notify.tv"},
                                         excluded=["notify.tv"]))
        self.assertIsNone(self.normalize("notify", "mobile_app_a", {"message": "request_location_update"}))
        self.assertIsNone(self.normalize("notify", "mobile_app_a", {"message": "clear_notification"}))
        self.assertEqual(self.normalize("notify", "mobile_app_a", {"message": "clear_notification", "data": {"tag": "t"}}),
                         {"command": "clear", "targets": ["notify.mobile_app_a"], "tag": "t"})
        self.assertIsNone(self.normalize("light", "turn_on", {"message": "x"}))
        self.assertIsNone(self.normalize("notify", "mobile_app_a", {"title": "no message"}))

    def test_spoken_text_and_long_messages(self):
        record = self.normalize("notify", "mobile_app_a", {"message": "TTS", "data": {"tts_text": "Achtung"}})
        self.assertEqual(record["message"], "Achtung")
        long = self.normalize("notify", "mobile_app_a", {"message": "x" * 5000})
        self.assertEqual(len(long["message"]), history.MAX_TEXT)

    def test_bell_notifications_only_when_enabled_and_not_our_mirror(self):
        call = {"message": "Neues Gerät", "title": "Gefunden", "notification_id": "discovery"}
        self.assertIsNone(self.normalize("persistent_notification", "create", call))
        record = self.normalize("persistent_notification", "create", call, record_persistent=True)
        self.assertEqual(record["targets"], ["persistent_notification"])
        mirror = {"message": "Wasser", "notification_id": "rn_wasser"}
        self.assertIsNone(self.normalize("persistent_notification", "create", mirror, record_persistent=True))
        self.assertIsNone(self.normalize("persistent_notification", "dismiss", call, record_persistent=True))


class TrackerTests(unittest.TestCase):
    def test_origin_from_the_run_context_only(self):
        tracker = history.OriginTracker(ttl=10)
        tracker.remember("ctx", "automation", "automation.door", "Tür", now=0)
        self.assertEqual(tracker.resolve("ctx", None, now=5)["entity_id"], "automation.door")
        self.assertEqual(tracker.resolve("ctx", "user1", now=11), {"kind": "user", "entity_id": None,
                                                                    "name": None, "user_id": "user1"})
        self.assertEqual(tracker.resolve("other", None, now=5)["kind"], "unknown")

    def test_expiring_set(self):
        seen = history.ExpiringSet(ttl=60)
        seen.add("a")
        self.assertIn("a", seen)
        self.assertNotIn("b", seen)
        seen.add("old", now=-1000)
        self.assertNotIn("old", seen)


class FakeBus:
    def __init__(self):
        self.listeners = []

    def async_listen(self, event_type, callback, event_filter=None):
        self.listeners.append((event_type, callback, event_filter))
        return lambda: self.listeners.remove((event_type, callback, event_filter))

    def fire(self, event_type, data, context):
        for kind, callback, event_filter in list(self.listeners):
            if kind == event_type and (event_filter is None or event_filter(data)):
                callback(types.SimpleNamespace(data=data, context=context))


class FakeHass:
    def __init__(self):
        self.bus = FakeBus()
        self.tasks = []
        self.states = types.SimpleNamespace(get=lambda entity_id: types.SimpleNamespace(name="Tür-Automation"))

    def async_create_task(self, coro):
        task = asyncio.ensure_future(coro)
        self.tasks.append(task)
        return task

    async def settle(self):
        while self.tasks:
            await self.tasks.pop(0)


def context(identifier, user_id=None):
    return types.SimpleNamespace(id=identifier, user_id=user_id, parent_id=None)


class StoreTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = store_module.QueueStore(str(Path(self.tmp.name) / "queue.db"))

    async def asyncTearDown(self):
        self.tmp.cleanup()

    def record(self, message="Hallo", targets=("notify.mobile_app_a",), **details):
        return {"service": targets[0], "targets": list(targets), "title": "T", "message": message,
                "details": details}

    async def test_tag_replaces_older_notification_on_the_same_target_only(self):
        origin = {"kind": "unknown"}
        first = await self.db.add_external(self.record("eins", tag="door"), origin, now=100)
        other = await self.db.add_external(self.record("anders", ("notify.mobile_app_b",), tag="door"), origin, now=101)
        second = await self.db.add_external(self.record("zwei", tag="door"), origin, now=102)
        self.assertEqual((await self.db.external_detail(first))["status"], "replaced")
        self.assertEqual((await self.db.external_detail(other))["status"], "called")
        self.assertEqual((await self.db.external_detail(second))["status"], "called")
        self.assertEqual(await self.db.clear_external_tag(["notify.mobile_app_a"], "door", now=103), 1)
        self.assertEqual((await self.db.external_detail(second))["status"], "cleared")

    async def test_answer_marks_newest_notification_offering_the_button(self):
        origin = {"kind": "unknown"}
        offered = await self.db.add_external(self.record(actions=[{"action": "OPEN", "title": "Öffnen"}]), origin)
        await self.db.add_external(self.record("ohne Button"), origin)
        self.assertEqual(await self.db.answer_external("OPEN"), offered)
        detail = await self.db.external_detail(offered)
        self.assertEqual((detail["status"], detail["answer"]), ("answered", "OPEN"))
        self.assertIsNone(await self.db.answer_external("UNKNOWN"))

    async def test_timeline_merges_archive_and_direct_newest_first_with_search(self):
        job = await self.db.enqueue("Reliable Text", "Archiv", "notify.mobile_app_a", "info", 0, None, "always", 100)
        await self.db.succeeded(job)
        await self.db.add_external(self.record("Direkter Text"), {"kind": "automation", "entity_id": "automation.a",
                                                                 "name": "A"})
        items = await self.db.timeline("all")
        self.assertEqual([item["source"] for item in items], ["direct", "reliable"])
        self.assertNotIn("message", items[0])           # index without bodies
        self.assertEqual([i["source"] for i in await self.db.timeline("reliable")], ["reliable"])
        self.assertEqual([i["source"] for i in await self.db.timeline("all", "direkter")], ["direct"])
        summary = await self.db.external_summary()
        self.assertEqual((summary["direct"], summary["reliable"]), (1, 1))
        self.assertEqual(summary["senders"][0]["origin_entity"], "automation.a")
        self.assertEqual(summary["senders"][0]["services"], ["notify.mobile_app_a"])

    async def test_retention_and_row_limit(self):
        origin = {"kind": "unknown"}
        await self.db.add_external(self.record("alt"), origin, retention_days=1, now=0)
        for index in range(4):
            await self.db.add_external(self.record(f"neu {index}"), origin, retention_days=1, max_rows=3,
                                       now=200000 + index)
        items = await self.db.timeline("direct")
        self.assertEqual(len(items), 3)
        await self.db.prune_external(1, now=200000 + 2 * 86400)
        self.assertEqual(await self.db.timeline("direct"), [])
        await self.db.add_external(self.record(), origin)
        self.assertEqual(await self.db.clear_external(), 1)


class RecorderTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = store_module.QueueStore(str(Path(self.tmp.name) / "queue.db"))
        self.hass = FakeHass()
        self.settings = {**history.DEFAULT_EXTERNAL, "enabled": True}
        self.recorder = history.ExternalRecorder(self.hass, self.db, lambda: self.settings,
                                                 lambda: frozenset({"notify.reliable_own"}))

    async def asyncTearDown(self):
        await self.hass.settle()
        self.tmp.cleanup()

    def call(self, service, data, ctx):
        self.hass.bus.fire("call_service", {"domain": "notify", "service": service, "service_data": data}, ctx)

    async def test_disabled_recorder_does_not_listen(self):
        self.settings["enabled"] = False
        self.recorder.start()
        self.assertEqual(self.hass.bus.listeners, [])

    async def test_records_direct_calls_with_origin_and_skips_own_deliveries(self):
        self.recorder.start()
        self.assertTrue(all(callback._hass_callback for _, callback, _ in self.hass.bus.listeners))
        run = context("run1")
        self.hass.bus.fire("automation_triggered", {"entity_id": "automation.door", "name": "Tür"}, run)
        self.call("mobile_app_a", {"message": "Tür offen"}, run)
        self.call("mobile_app_a", {"message": "vom Benutzer"}, context("ui", user_id="u1"))
        # Own delivery: by context ...
        self.recorder.own_contexts.add("own")
        self.call("mobile_app_a", {"message": "eigene"}, context("own"))
        # ... and a legacy group's member call, which runs with a new context inside our delivery.
        token = history.OWN_DELIVERY.set(True)
        try:
            self.call("mobile_app_b", {"message": "Gruppenmitglied"}, context("member"))
        finally:
            history.OWN_DELIVERY.reset(token)
        # Our own notify entity called by an automation is in the archive already.
        self.call("send_message", {"message": "über Entität", "entity_id": "notify.reliable_own"}, context("x"))
        self.hass.bus.fire("call_service", {"domain": "light", "service": "turn_on", "service_data": {}}, context("y"))
        await self.hass.settle()
        items = await self.db.timeline("direct")
        self.assertEqual([(i["origin_kind"], i["origin_entity"], i["origin_name"]) for i in items],
                         [("user", None, None), ("automation", "automation.door", "Tür")])

    async def test_clear_command_and_button_answer(self):
        self.recorder.start()
        self.call("mobile_app_a", {"message": "Tor?", "data": {"tag": "gate", "actions": [{"action": "OPEN_GATE",
                                                                                            "title": "Öffnen"}]}},
                  context("a"))
        await self.hass.settle()
        self.recorder.on_mobile_action(types.SimpleNamespace(data={"action": "OPEN_GATE"}, context=context("b")))
        await self.hass.settle()
        item = (await self.db.timeline("direct"))[0]
        self.assertEqual(item["status"], "answered")
        self.call("mobile_app_a", {"message": "Neu", "data": {"tag": "gate"}}, context("c"))
        self.call("mobile_app_a", {"message": "clear_notification", "data": {"tag": "gate"}}, context("d"))
        await self.hass.settle()
        self.assertEqual([i["status"] for i in await self.db.timeline("direct")], ["cleared", "answered"])
        self.recorder.stop()
        self.assertEqual(self.hass.bus.listeners, [])

    async def test_notify_group_member_calls_are_shown_at_the_group_entry(self):
        self.recorder.start()
        run = context("run2")
        self.hass.bus.fire("automation_triggered", {"entity_id": "automation.dinner", "name": "Essen"}, run)
        # Legacy group: members are called in new contexts without user or run.
        self.call("family", {"message": "Essen ist fertig"}, run)
        await self.hass.settle()
        self.call("mobile_app_a", {"message": "Essen ist fertig"}, context("m1"))
        self.call("mobile_app_b", {"message": "Essen ist fertig"}, context("m2"))
        await self.hass.settle()
        items = await self.db.timeline("direct")
        self.assertEqual(len(items), 1)
        detail = await self.db.external_detail(items[0]["id"])
        self.assertEqual(detail["targets"], ["notify.family"])
        self.assertEqual(detail["details"]["members"], ["notify.mobile_app_a", "notify.mobile_app_b"])

    async def test_group_entity_members_merge_but_two_separate_sends_stay_two_entries(self):
        group = types.SimpleNamespace(name="Displays", attributes={"entity_id": ["notify.kitchen", "notify.hall"]})
        self.hass.states = types.SimpleNamespace(get=lambda entity_id: group if entity_id == "notify.displays" else None)
        self.recorder.start()
        ctx = context("panel", user_id="u1")
        self.call("send_message", {"message": "Hallo", "entity_id": "notify.displays"}, ctx)
        self.call("send_message", {"message": "Hallo", "entity_id": ["notify.kitchen", "notify.hall"]}, ctx)
        await self.hass.settle()
        self.assertEqual(len(await self.db.timeline("direct")), 1)
        # An automation that sends the same text to two phones one after the other: two notifications.
        run = context("run3")
        self.hass.bus.fire("automation_triggered", {"entity_id": "automation.two", "name": "Zwei"}, run)
        self.call("mobile_app_a", {"message": "Zweimal"}, run)
        self.call("mobile_app_b", {"message": "Zweimal"}, run)
        await self.hass.settle()
        self.assertEqual([i["targets"] for i in await self.db.timeline("direct")][:2],
                         [["notify.mobile_app_b"], ["notify.mobile_app_a"]])

    async def test_bell_notifications_follow_the_option(self):
        self.settings["record_persistent"] = True
        self.recorder.start()
        self.hass.bus.fire("call_service", {"domain": "persistent_notification", "service": "create",
                                            "service_data": {"message": "Login fehlgeschlagen"}}, context("p"))
        await self.hass.settle()
        self.assertEqual((await self.db.timeline("direct"))[0]["targets"], ["persistent_notification"])


class IntegrationWiringTests(unittest.TestCase):
    """The manager must hand its own deliveries to the recorder (source check, no HA runtime)."""

    def test_deliver_uses_own_context_and_marker(self):
        source = (ROOT / "__init__.py").read_text(encoding="utf-8")
        deliver = source[source.index("    async def _deliver"):source.index("    async def _on_dead_letter")]
        self.assertIn("self.external.own_contexts.add(context.id)", deliver)
        self.assertIn("OWN_DELIVERY.set(True)", deliver)
        self.assertIn("context=context", deliver)
        self.assertIn("self.external.on_mobile_action(event)", source)
        dashboard = (ROOT / "dashboard.py").read_text(encoding="utf-8")
        for command in ("timeline", "external_detail", "external_summary", "set_external_history",
                        "clear_external_history"):
            self.assertIn(f"'reliable_notify/{command}'", dashboard)


if __name__ == "__main__":
    unittest.main()
