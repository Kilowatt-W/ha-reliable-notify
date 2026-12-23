"""v3.11.0: per-user history, general settings as form fields, network errors and failed attempts."""
import importlib.util
import json
import sys
import tempfile
import time
import types
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "custom_components" / "reliable_notify"
PKG = "rn_test_v3110"
package = types.ModuleType(PKG)
package.__path__ = [str(ROOT)]
sys.modules[PKG] = package


def load(name):
    spec = importlib.util.spec_from_file_location(PKG + "." + name, ROOT / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


users = load("user_history")
general = load("general")
retry = load("retry")
store_module = load("store")

ROUTES = {
    "recipients": {
        "phone_a": {"action": "notify.mobile_app_phone_a", "data": {}},
        "phone_b": {"action": "notify.mobile_app_phone_b", "data": {}},
        "chat_a": {"action": "notify.send_message", "target_entity": "notify.chat_a"},
        "chat_b": {"action": "notify.send_message", "target_entity": "notify.chat_b"},
    },
    "groups": {"all": ["phone_a", "phone_b"]},
    "persons": {"anna": {"entity": "person.anna", "channels": {"chat": "chat_a"}, "preferred": {"info": "chat"}}},
}
APPS = [("user_a", "Phone A"), ("user_b", "Phone B"), (None, "Old"), ("user_a", None)]
PEOPLE = {"person.anna": "user_a"}


class DestinationTests(unittest.TestCase):
    def of(self, user_id, extra=None):
        return users.user_destinations(user_id, ROUTES, {"users": extra or {}}, APPS, PEOPLE)

    def test_own_app_and_person_channels(self):
        self.assertEqual(self.of("user_a"), ({"notify.mobile_app_phone_a"}, {"phone_a", "chat_a", "notify.chat_a"}))
        self.assertEqual(self.of("user_b"), ({"notify.mobile_app_phone_b"}, {"phone_b"}))

    def test_unknown_user_gets_nothing(self):
        self.assertEqual(self.of("stranger"), (set(), set()))

    def test_assigned_targets_cover_their_device_or_entity(self):
        actions, targets = self.of("user_b", {"user_b": ["phone_a", "chat_b"]})
        self.assertEqual(actions, {"notify.mobile_app_phone_a", "notify.mobile_app_phone_b"})
        self.assertEqual(targets, {"phone_a", "phone_b", "chat_b", "notify.chat_b"})

    def test_settings_validation(self):
        self.assertEqual(users.validate_user_history(None), {"sidebar": False, "users": {}})
        value = users.validate_user_history({"sidebar": True, "users": {"abc": ["Chat_A", "chat_a"], "empty": []}})
        self.assertEqual(value, {"sidebar": True, "users": {"abc": ["chat_a"]}})
        for bad in ([], {"sidebar": 1}, {"other": 1}, {"users": []}, {"users": {"a b": []}},
                    {"users": {"a": "chat"}}, {"users": {"a": ["x y"]}}, {"users": {"a": [1]}}):
            with self.assertRaises(ValueError, msg=bad):
                users.validate_user_history(bad)

    def test_tap_target_validation(self):
        for good in ("", "/reliable-notify-history", "/lovelace/0?x=1", "https://ha.example/x"):
            self.assertEqual(users.validate_archive_url(good), good)
        self.assertEqual(users.validate_archive_url(None), "")
        for bad in ("javascript:alert(1)", "//evil.example", "lovelace/0", "/a b", "https://", 5, "/" + "x" * 500):
            with self.assertRaises(ValueError, msg=bad):
                users.validate_archive_url(bad)


class GeneralTests(unittest.TestCase):
    def test_defaults_and_round_trip(self):
        values = general.general_settings({"target_entity": None, "retry_interval": 60})
        self.assertEqual((values["target_entity"], values["retry_interval"]), ("", 60))
        self.assertEqual(general.validate_general(values), values)

    def test_invalid_values(self):
        for bad in ([], {"unknown": 1}, {"retry_interval": 5}, {"retry_interval": True}, {"dead_letter_days": 0},
                    {"companion_grouping": "yes"}, {"incident_mirror": "x"}, {"daily_report_time": "25:00"},
                    {"daily_report_recipient": "A b"}, {"target_entity": "light.x"},
                    {"target_entity": "notify.reliable_x"}, {"target_entity": "notify.renamed"}):
            with self.assertRaises(ValueError, msg=bad):
                general.validate_general(bad, own_entities={"notify.renamed"})


class ClassificationTests(unittest.TestCase):
    def test_wrapped_connection_errors_are_network(self):
        class ConnectError(Exception):
            """httpx.ConnectError look-alike"""
        class HomeAssistantError(Exception):
            """HA look-alike"""
        try:
            try:
                raise ConnectError("")
            except ConnectError as err:
                raise HomeAssistantError("Action failed.") from err
        except HomeAssistantError as err:
            self.assertEqual(retry.classify_error(err).kind, "network")
        self.assertEqual(retry.classify_error(HomeAssistantError("Action failed. httpx.ConnectError: ")).kind, "network")
        self.assertEqual(retry.classify_error(HomeAssistantError("something else")).kind, "unknown")
        self.assertEqual(retry.classify_error(HomeAssistantError("Bad Request: timeout")).kind, "invalid_payload")


class StoreTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db = store_module.QueueStore(Path(self.tmp.name) / "queue.db")

    async def archive(self, identifier, action, target, age, message="text", title=None):
        await self.db._run(lambda con: con.execute(
            """INSERT INTO message_archive(id,title,message,target,action,priority,status,created_at,updated_at)
               VALUES(?,?,?,?,?,'info','sent',?,?)""",
            (identifier, title, message, target, action, time.time() - age, time.time())))

    async def fill(self):
        await self.archive(1, "notify.mobile_app_phone_a", "phone_a", 50, "old for A")
        await self.archive(2, "notify.mobile_app_phone_b", "phone_b", 40, "secret for B")
        await self.archive(3, "telegram_bot.send_message", "notify.chat_a", 30, "chat")
        await self.archive(4, "reliable_notify.staged", "phone_a", 20, "staged")
        origin = {"kind": "automation", "entity_id": "automation.x", "name": "X", "user_id": "someone"}
        await self.db.add_external({"service": "notify.mobile_app_phone_a", "targets": ["notify.mobile_app_phone_a"],
                                    "message": "direct A", "details": {"tag": "t"}}, origin, "ctx")
        group = await self.db.add_external({"service": "notify.family", "targets": ["notify.family"],
                                            "message": "group", "details": {}}, origin, "ctx2")
        await self.db.add_external_members(group, ["notify.mobile_app_phone_b"])

    async def test_users_only_see_their_own_notifications(self):
        await self.fill()
        for user_id, expected in (("user_a", {"old for A", "chat", "direct A"}), ("user_b", {"secret for B", "group"}),
                                  ("stranger", set())):
            actions, targets = users.user_destinations(user_id, ROUTES, {}, APPS, PEOPLE)
            items = await self.db.user_timeline(actions, targets)
            self.assertEqual({item["message"] for item in items}, expected, user_id)
        everything = await self.db.user_timeline()
        self.assertEqual(len(everything), 5)
        text = json.dumps(everything)
        for hidden in ("context_id", "user_id", "someone", "origin_entity", "last_error", "payload"):
            self.assertNotIn(hidden, text)

    async def test_search_limit_and_tapped_entry(self):
        await self.fill()
        actions, targets = users.user_destinations("user_a", ROUTES, {}, APPS, PEOPLE)
        self.assertEqual([i["message"] for i in await self.db.user_timeline(actions, targets, "CHAT")], ["chat"])
        self.assertEqual([i["message"] for i in await self.db.user_timeline(actions, targets, "", 1)], ["direct A"])
        tapped = await self.db.user_timeline(actions, targets, "", 1, 1)
        self.assertEqual([i["message"] for i in tapped], ["direct A", "old for A"])
        # Another user's archive id is never handed out.
        foreign = await self.db.user_timeline(actions, targets, "", 1, 2)
        self.assertNotIn("secret for B", {i["message"] for i in foreign})

    async def test_app_commands_are_no_notifications(self):
        """3.12.1: clear_notification sent through a Reliable target is a command, not an entry."""
        await self.fill()
        await self.archive(9, "notify.mobile_app_phone_a", "phone_a", 1, " clear_notification ")
        await self.archive(10, "notify.mobile_app_phone_a", "phone_a", 2, "Use clear_notification")
        actions, targets = users.user_destinations("user_a", ROUTES, {}, APPS, PEOPLE)
        # A command takes no place in the limited list and is not handed out by its id either.
        newest = await self.db.user_timeline(actions, targets, "", 2, 9)
        self.assertEqual([i["message"] for i in newest], ["direct A", "Use clear_notification"])
        self.assertNotIn(9, {i["id"] for i in await self.db.user_timeline() if i["source"] == "reliable"})
        reliable = {i["id"] for i in await self.db.timeline("reliable")}
        self.assertEqual(reliable, {1, 2, 3, 4, 10})
        self.assertEqual({i["id"] for i in await self.db.timeline("reliable", "clear_notification")}, {10})
        self.assertEqual((await self.db.external_summary())["reliable"], 5)

    async def test_failed_attempts_are_counted_and_visible_with_their_cause(self):
        self.assertEqual(await self.db.recent_failures(), 0)
        job = await self.db.enqueue("m", None, "notify.phone", "info", 0, None, "always", 100)
        await self.db.failed(job, 1, "ConnectError", 30, max_attempts=None, category="network")
        self.assertEqual(await self.db.recent_failures(), 1)
        self.assertEqual(await self.db.recent_failures(now=time.time() + 2 * 86400), 0)
        statistics = await self.db.statistics(7)
        failures = statistics["failures"]
        self.assertEqual((statistics["transports"], statistics["timeline"]), ([], []))
        self.assertIn(("retry", "network"), {(f["status"], f["category"]) for f in failures})
        # Daily delivery statistics count results, not attempts.
        rows = await self.db._run(lambda con: con.execute("SELECT status FROM delivery_daily").fetchall())
        self.assertEqual([tuple(row) for row in rows], [])


class WiringTests(unittest.TestCase):
    def test_history_command_checks_foreign_users_and_settings_need_admin(self):
        source = (ROOT / "dashboard.py").read_text(encoding="utf-8")
        mine = source[source.index("async def my_history"):source.index("async def user_history_settings")]
        self.assertIn("if user_id != user.id and not user.is_admin:", mine)
        self.assertLess(mine.index("not user.is_admin"), mine.index("user_timeline"))
        for name in ("user_history_settings", "set_user_history"):
            body = source[source.index(f"async def {name}"):][:260]
            self.assertIn("admin_manager(hass, connection, msg)", body)
        init = (ROOT / "__init__.py").read_text(encoding="utf-8")
        panel = init[init.index('webcomponent_name="reliable-notify-history-panel"'):][:600]
        self.assertIn("require_admin=False", panel)
        self.assertIn('async_remove_panel(hass,HISTORY_PATH.strip("/")', init)

    def test_one_version_everywhere(self):
        version = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))["version"]
        init = (ROOT / "__init__.py").read_text(encoding="utf-8")
        for name in ("alarm-card", "panel", "card"):
            self.assertIn(f"reliable-notify-{name}.js?v={version}", init)
        for name in ("alarm-card", "panel"):
            text = (ROOT / f"reliable-notify-{name}.js").read_text(encoding="utf-8")
            self.assertIn(f"reliable-notify-card.js?v={version}", text)


if __name__ == "__main__":
    unittest.main()
