import json
import sqlite3
import unittest

import collect_tree as tree


class WorkerReasoningTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.execute("""create table journal_items(
            session_id,turn_item_id,epoch,ordinal,hidden,message_role,payload_json,item_id)""")

    def add(self, sid, turn, role, text, hidden=0):
        payload = json.dumps(dict(body=dict(kind="message", role=role,
                                            blocks=[dict(type="text", text=text)])))
        self.db.execute(
            "insert into journal_items values(?,?,0,0,?,?,?,?)",
            (sid, turn, hidden, role, payload, f"{sid}:{turn}:{role}:{text}"),
        )

    def test_latest_reasoning_is_redacted_and_bounded(self):
        self.add("s1", "t1", "reasoning", "old thought")
        self.add("s1", "t1", "reasoning", "password: private " + "x" * 900)
        self.assertNotIn("old thought", tree.latest_reasoning(self.db, "s1", "t1"))
        text = tree.latest_reasoning(self.db, "s1", "t1")
        self.assertLessEqual(len(text), 500)
        self.assertNotIn("private", text)

    def test_latest_reasoning_ignores_hidden_and_other_sessions(self):
        self.add("s1", "t1", "reasoning", "visible")
        self.add("s1", "t1", "reasoning", "hidden", hidden=1)
        self.add("s2", "t1", "reasoning", "other")
        self.assertEqual(tree.latest_reasoning(self.db, "s1", "t1"), "visible")
        self.assertIsNone(tree.latest_reasoning(self.db, "s1", "missing"))
        self.add("s1", "t2", "reasoning", "")
        self.assertIsNone(tree.latest_reasoning(self.db, "s1", "t2"))

    def test_summary_keeps_reasoning_without_assistant_preview(self):
        row = dict(
            start=1, last=2, model="m", status="completed", count=2,
            detail="", reasoning="thinking step",
        )
        node = tree.sessions_tree([{
            "id": "Orca:worker", "sid": "worker", "source": "Orca", "parent": None,
            "title": "Worker", "project": "p", "workspace": "/w", "start": 1, "last": 2,
            "status": "completed", "model": "m", "effort": None, "detail": "", "logs": [],
            "count": 2, "context": None, "turnCount": 1, **row,
        }], [])
        node = node["nodes"][0]
        self.assertEqual(node["preview"], "")
        self.assertEqual(node["rounds"][0]["reasoning"], "thinking step")
        self.assertEqual(node["rounds"][0].get("reply", ""), "")


if __name__ == "__main__":
    unittest.main()
