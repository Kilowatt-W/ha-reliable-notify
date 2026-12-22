"""v3.12.0: incident.auto_acknowledge – an incident acknowledges itself once the cause is gone."""
import ast
import importlib.util
import sqlite3
import sys
import tempfile
import time
import types
import unittest
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "custom_components" / "reliable_notify"
PKG = "rn_test_v3120"
package = types.ModuleType(PKG)
package.__path__ = [str(ROOT)]
sys.modules[PKG] = package


def load(name):
    spec = importlib.util.spec_from_file_location(PKG + "." + name, ROOT / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


store_module = load("store")
ack_module = load("acknowledgement")
WINDOW = {"source_entity": "binary_sensor.window", "auto_acknowledge": True}


def job(key, incident, priority="critical"):
    return {"message": "Fenster offen", "title": "Fenster", "target": "tg", "priority": priority, "ttl": 0,
            "dedup_key": key, "strategy": "always", "action": "telegram_bot.send_message", "payload": {"chat_id": 1},
            "ack_plan": {"key": key, "steps": [{"after": 60, "recipients": ["tg"]}],
                         "incident": ack_module.validate_incident(incident), "message_type": "windows"}}


class ValidationTests(unittest.TestCase):
    def test_boolean_and_off_by_default(self):
        self.assertFalse(ack_module.validate_incident({})["auto_acknowledge"])
        self.assertTrue(ack_module.validate_incident({"auto_acknowledge": True})["auto_acknowledge"])
        for bad in ("yes", 1, None):
            with self.assertRaises(ValueError):
                ack_module.validate_incident({"auto_acknowledge": bad})


class StoreTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "q.db"
        self.db = store_module.QueueStore(self.path)

    async def asyncTearDown(self):
        self.tmp.cleanup()

    async def test_resolving_acknowledges_and_closes_a_critical_incident(self):
        await self.db.enqueue_many([job("window", WINDOW)], 100)
        await self.db.enqueue_many([job("burner", {"source_entity": "binary_sensor.burner"})], 100)
        self.assertEqual(len(await self.db.due_escalations(time.time() + 61)), 2)  # reminders run while it is open
        window = await self.db.act_on_incident("window", "resolve", "source:binary_sensor.window")
        self.assertEqual((window["state"], window["acknowledged_by"], window["resolved_by"], window["auto_acknowledged"]),
                         ("closed", "auto_acknowledge", "source:binary_sensor.window", True))
        burner = await self.db.act_on_incident("burner", "resolve", "source:binary_sensor.burner")
        self.assertEqual(burner["state"], "resolved")  # unchanged without the option
        self.assertNotIn("auto_acknowledged", burner)
        self.assertEqual([r["dedup_key"] for r in await self.db.incidents()], ["burner"])
        self.assertEqual([r["ack_key"] for r in await self.db.due_escalations(time.time() + 61)], ["burner"])
        self.assertEqual([(e["action"], e["by"]) for e in await self.db.incident_history("window")],
                         [("acknowledged", "auto_acknowledge"), ("resolved", "source:binary_sensor.window"),
                          ("created", "enqueue")])

    async def test_pending_reminder_is_cancelled_and_other_messages_stay(self):
        await self.db.enqueue_many([job("window", WINDOW)], 100)
        import hashlib
        reminder = "rn_esc_" + hashlib.sha256(b"window").hexdigest()[:16]
        plain = {key: value for key, value in job("x", {}).items() if key != "ack_plan"}
        await self.db.enqueue_many([{**plain, "dedup_key": reminder}, {**plain, "dedup_key": "other"}], 100)
        await self.db.act_on_incident("window", "resolve", "x")
        with closing(sqlite3.connect(self.path)) as con:
            keys = {row[0] for row in con.execute("SELECT dedup_key FROM messages")}
        self.assertEqual(keys, {"window", "other"})

    async def test_manual_acknowledgement_keeps_the_person(self):
        await self.db.enqueue_many([job("window", WINDOW)], 100)
        self.assertEqual((await self.db.act_on_incident("window", "ack", "Anna"))["state"], "acknowledged")
        record = await self.db.act_on_incident("window", "resolve", "x")
        self.assertEqual((record["state"], record["acknowledged_by"]), ("closed", "Anna"))
        self.assertNotIn("auto_acknowledged", record)

    async def test_new_report_and_reopen_start_again_and_the_option_can_be_removed(self):
        await self.db.enqueue_many([job("window", WINDOW)], 100)
        await self.db.act_on_incident("window", "resolve", "x")
        self.assertIsNone(await self.db.act_on_incident("window", "reactivate", "x"))
        self.assertEqual((await self.db.act_on_incident("window", "reopen", "x"))["state"], "active")
        self.assertEqual((await self.db.act_on_incident("window", "resolve", "x"))["state"], "closed")
        await self.db.enqueue_many([job("window", {"source_entity": "binary_sensor.window"})], 100)
        self.assertEqual((await self.db.incidents())[0]["state"], "active")
        self.assertEqual((await self.db.act_on_incident("window", "resolve", "x"))["state"], "resolved")

    async def test_existing_database_gets_the_column_switched_off(self):
        await self.db.enqueue_many([job("window", WINDOW)], 100)
        with closing(sqlite3.connect(self.path)) as con:
            con.execute("ALTER TABLE acknowledgements DROP COLUMN auto_acknowledge")
            con.commit()
        upgraded = store_module.QueueStore(self.path)
        self.assertFalse((await upgraded.incidents())[0]["auto_acknowledge"])
        self.assertEqual((await upgraded.act_on_incident("window", "resolve", "x"))["state"], "resolved")


class ManagerTests(unittest.IsolatedAsyncioTestCase):
    async def test_events_resolved_then_acknowledged(self):
        source = (ROOT / "__init__.py").read_text(encoding="utf-8")
        method = next(node for node in ast.walk(ast.parse(source))
                      if isinstance(node, ast.AsyncFunctionDef) and node.name == "incident_action")
        scope = {"INCIDENT_EVENTS": store_module.INCIDENT_EVENTS, "AUTO_ACKNOWLEDGE": store_module.AUTO_ACKNOWLEDGE}
        exec(compile(ast.Module([method], []), "incident_action", "exec"), scope)
        for automatic, expected in ((True, [("resolved", "source:x"), ("acknowledged", "auto_acknowledge")]),
                                    (False, [("resolved", "source:x")])):
            events = []

            class Store:
                async def act_on_incident(self, key, action, by, **options):
                    return {"dedup_key": key, "state": "closed", **({"auto_acknowledged": True} if automatic else {})}

            async def watch():
                events.append("watch")

            manager = types.SimpleNamespace(store=Store(), watch_incidents=watch,
                                            _fire_incident=lambda record, action, by: events.append((action, by)))
            await scope["incident_action"](manager, "window", "resolve", "source:x")
            self.assertEqual(events, expected + ["watch"])


if __name__ == "__main__":
    unittest.main()
