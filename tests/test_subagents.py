import hashlib
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import collect_tree as tree
import dsh
import navigation


def _make_orca_db(base: Path, rows, sessions):
    db_path = base / "agent-session-domain.db"
    db = sqlite3.connect(db_path)
    db.execute("create table agent_session_records(session_id text primary key, record_json text)")
    db.execute("""create table journal_items(
        session_id text, epoch text, item_id text, ordinal integer,
        hidden integer default 0, turn_item_id text, codex_thread_id text,
        kind text, message_role text, producer_agent_id text, payload_json text
    )""")
    for sid, rec in sessions.items():
        db.execute("insert into agent_session_records values(?, ?)", (sid, json.dumps(rec)))
    for row in rows:
        db.execute(
            "insert into journal_items values(?,?,?,?,?,?,?,?,?,?,?)",
            (
                row["session_id"],
                row.get("epoch", "e1"),
                row["item_id"],
                row.get("ordinal", 0),
                row.get("hidden", 0),
                row.get("turn_item_id"),
                row.get("codex_thread_id"),
                row.get("kind"),
                row.get("message_role"),
                row.get("producer_agent_id"),
                json.dumps(row["payload"]),
            ),
        )
    db.commit()
    db.close()


class SubagentCollectionTests(unittest.TestCase):
    def test_fast_only_for_codex_priority(self):
        with tempfile.TemporaryDirectory() as tmp:
            sessions = {
                sid: {"provider": provider, "options": {"serviceTier": tier, "effort": "max"}}
                for sid, provider, tier in [
                    ("fast", "codex", "priority"), ("normal", "codex", "default"),
                    ("unknown", "codex", None), ("other", "antigravity", "priority")
                ]
            }
            rows = [dict(session_id=sid, item_id="turn-"+sid, kind="turn",
                         payload={"body": {"state": "working", "startedAt": tree.now()}})
                    for sid in sessions]
            _make_orca_db(Path(tmp), rows, sessions)
            with patch.dict("os.environ", {"ORCA_USER_DATA_PATH": tmp}), \
                 patch.object(dsh, "active", return_value=None), patch.object(dsh, "quota", return_value=None):
                turns, _, _, _ = tree.orca(set(sessions))
                nodes = tree.sessions_tree(turns.values(), [])["nodes"]
            self.assertEqual(len(nodes), 4)
            self.assertEqual([n["id"] for n in nodes if n.get("fast")], ["Orca:fast"])

    def setUp(self):
        tree._AGY_CACHE.clear()

    def test_split_agy_model(self):
        self.assertEqual(tree.split_agy_model("gemini-helium-low"), ("gemini-helium", "low"))
        self.assertEqual(tree.split_agy_model("gemini-4-neon-xhigh"), ("gemini-4-neon", "xhigh"))
        self.assertEqual(tree.split_agy_model("gemini-4-carbon-medium"), ("gemini-4-carbon", "medium"))
        self.assertEqual(tree.split_agy_model("claude-sonnet-4-6"), ("claude-sonnet-4-6", None))
        self.assertEqual(tree.split_agy_model(""), ("", None))

    def test_agy_subagent_meta_parses_transcript_and_rejects_bad_id(self):
        parent_sid = "ef7292ee-d5ef-44ce-a7b2-7df9915531a9"
        sub_id = "88480fe6-30e1-459f-8e5c-dfa0159c8a04"
        bucket = hashlib.sha256(parent_sid.encode()).hexdigest()[:32]
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            tfile = base / "agy-sessions" / bucket / "brain" / sub_id / ".system_generated" / "logs" / "transcript.jsonl"
            tfile.parent.mkdir(parents=True)
            lines = [
                json.dumps({"step_index": 0, "type": "SYSTEM_MESSAGE", "content": "ignored"}),
                json.dumps({
                    "step_index": 1, "type": "PLANNER_RESPONSE", "model": "gemini-helium-low",
                    "input_tokens": 10000, "cache_read_tokens": 0, "output_tokens": 200,
                    "created_at": "2026-12-22T07:33:31Z",
                }),
                json.dumps({"step_index": 2, "type": "GENERIC", "content": "tool output"}),
                json.dumps({
                    "step_index": 3, "type": "PLANNER_RESPONSE", "model": "gemini-helium-low",
                    "input_tokens": 3000, "cache_read_tokens": 47000, "output_tokens": 312,
                    "created_at": "2026-12-22T07:34:32Z",
                }),
            ]
            tfile.write_text("\n".join(lines) + "\n", encoding="utf8")

            meta = tree.agy_subagent_meta(base, parent_sid, sub_id, window_hint=1048576)
            self.assertEqual(meta["model"], "gemini-helium")
            self.assertEqual(meta["effort"], "low")
            self.assertEqual(meta["steps"], 2)
            self.assertEqual(meta["context"], {"usedTokens": 50312, "windowTokens": 1048576, "estimated": True})
            self.assertGreater(meta["last"], 0)
            self.assertEqual(tree.agy_subagent_meta(base, parent_sid, "../escape"), {})

    def test_antigravity_subagents_read_producer_items_and_transcript(self):
        parent_sid = "ef7292ee-d5ef-44ce-a7b2-7df9915531a9"
        turn_id = "turn-1"
        sub_run = "be720271-92ca-47bc-96a0-b377e5f5db28"
        sub_done = "88480fe6-30e1-459f-8e5c-dfa0159c8a04"
        now_ms = tree.now()

        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            bucket = hashlib.sha256(parent_sid.encode()).hexdigest()[:32]
            for sid, model, in_tok, cache_tok in [
                (sub_run, "gemini-helium-low", 4000, 46000),
                (sub_done, "gemini-4-neon-high", 2000, 28000),
            ]:
                tf = base / "agy-sessions" / bucket / "brain" / sid / ".system_generated" / "logs" / "transcript.jsonl"
                tf.parent.mkdir(parents=True)
                tf.write_text(json.dumps({
                    "step_index": 1, "type": "PLANNER_RESPONSE", "model": model,
                    "input_tokens": in_tok, "cache_read_tokens": cache_tok, "output_tokens": 100,
                }) + "\n", encoding="utf8")

            sessions = {
                parent_sid: {
                    "provider": "antigravity",
                    "conversationName": "PERF-56 Worker",
                    "location": {"workspaceId": "ws::E:/projects/demo"},
                    "options": {"model": "gemini-4-neon"},
                }
            }
            rows = [
                {
                    "session_id": parent_sid, "item_id": turn_id, "ordinal": 1,
                    "kind": "turn", "payload": {
                        "body": {
                            "state": "working", "startedAt": now_ms - 60000,
                            "contextUsage": {"used": {"usedTokens": 200000, "windowTokens": 1048576}},
                        }
                    },
                },
                {
                    "session_id": parent_sid, "item_id": "parent-tool", "ordinal": 2,
                    "turn_item_id": turn_id, "kind": "tool-call",
                    "payload": {
                        "observedAt": now_ms - 50000,
                        "body": {"kind": "tool-call", "name": "read_file", "state": "completed",
                                 "input": {"file_path": "E:/projects/demo/main.py"}},
                    },
                },
                {
                    "session_id": parent_sid, "item_id": f"orca:subagent%3A{sub_run}", "ordinal": 3,
                    "turn_item_id": turn_id, "kind": "message", "message_role": "system",
                    "payload": {
                        "observedAt": now_ms - 40000,
                        "body": {"kind": "message", "role": "system", "blocks": [{
                            "type": "subagent", "id": sub_run, "label": "Backend Core Cache Engineer",
                            "state": "working", "startedAt": now_ms - 40000,
                            "run": "acp-child-run:1",
                        }]},
                    },
                },
                {
                    "session_id": parent_sid, "item_id": f"orca:subagent%3A{sub_done}", "ordinal": 4,
                    "turn_item_id": turn_id, "kind": "message", "message_role": "system",
                    "payload": {
                        "observedAt": now_ms - 40000,
                        "body": {"kind": "message", "role": "system", "blocks": [{
                            "type": "subagent", "id": sub_done, "label": "Frontend Perf Engineer",
                            "state": "completed", "startedAt": now_ms - 40000, "settledAt": now_ms - 10000,
                            "lastMessage": "Completed frontend fixes.", "run": "acp-child-run:2",
                        }]},
                    },
                },
                # Subagent rows with turn_item_id=None (real Antigravity schema)
                {
                    "session_id": parent_sid, "item_id": "sub-run-read", "ordinal": 5,
                    "turn_item_id": None, "kind": "tool-call", "producer_agent_id": sub_run,
                    "payload": {
                        "observedAt": now_ms - 25000,
                        "body": {"kind": "tool-call", "name": "read_file", "state": "completed",
                                 "input": {"file_path": "E:/projects/demo/cache.py"}},
                    },
                },
                {
                    "session_id": parent_sid, "item_id": "sub-run-think", "ordinal": 6,
                    "turn_item_id": None, "kind": "message", "message_role": "reasoning",
                    "producer_agent_id": sub_run,
                    "payload": {
                        "observedAt": now_ms - 20000,
                        "body": {"kind": "message", "role": "reasoning",
                                 "blocks": [{"type": "text", "text": "Checking lock contention on cache."}]},
                    },
                },
                {
                    "session_id": parent_sid, "item_id": "sub-run-exec", "ordinal": 7,
                    "turn_item_id": None, "kind": "tool-call", "producer_agent_id": sub_run,
                    "payload": {
                        "observedAt": now_ms - 5000,
                        "body": {"kind": "tool-call", "name": "execute", "state": "failed",
                                 "input": {"command": "pytest tests/test_cache.py"}},
                    },
                },
                {
                    "session_id": parent_sid, "item_id": "sub-done-think", "ordinal": 8,
                    "turn_item_id": None, "kind": "message", "message_role": "reasoning",
                    "producer_agent_id": sub_done,
                    "payload": {
                        "observedAt": now_ms - 15000,
                        "body": {"kind": "message", "role": "reasoning",
                                 "blocks": [{"type": "text", "text": "Should not clutter completed tree"}]},
                    },
                },
                {
                    "session_id": parent_sid, "item_id": "sub-done-edit", "ordinal": 9,
                    "turn_item_id": None, "kind": "tool-call", "producer_agent_id": sub_done,
                    "payload": {
                        "observedAt": now_ms - 12000,
                        "body": {"kind": "tool-call", "name": "edit_file", "state": "completed",
                                 "input": {"file_path": "E:/projects/demo/app.js"}},
                    },
                },
            ]
            _make_orca_db(base, rows, sessions)

            with patch.dict("os.environ", {"ORCA_USER_DATA_PATH": str(base)}), \
                 patch.object(tree, "ADAPTERS", ()), \
                 patch.object(tree, "codex_home", base), \
                 patch.object(dsh, "D", base), \
                 patch.object(dsh, "active", return_value=None), \
                 patch.object(dsh, "profile_parts", return_value={
                     ("unifiedTabs", "w1"): [{"contentType": "agent-session", "entityId": parent_sid}]
                 }):
                data = tree.tree()
                navigation.annotate(data["nodes"], base)

            nodes = {n["id"]: n for n in data["nodes"]}
            parent_node = nodes[f"Orca:{parent_sid}"]
            self.assertEqual(parent_node["count"], 1)  # Not polluted by subagent tool calls

            run_node = nodes[f"Antigravity:agy:{sub_run}"]
            self.assertEqual(run_node["parent"], f"Orca:{parent_sid}")
            self.assertEqual(run_node["source"], "Antigravity")
            self.assertEqual(run_node["harness"], "Orca")
            self.assertIsNone(run_node.get("canOpen"))
            self.assertEqual(run_node["status"], "running")
            self.assertEqual(run_node["model"], "gemini-helium")
            self.assertEqual(run_node["effort"], "low")
            self.assertEqual(run_node["steps"], 1)
            self.assertEqual(run_node["context"], {"used": 50100, "window": 1048576, "estimated": True})
            self.assertEqual(run_node["count"], 2)
            self.assertEqual(len(run_node["logs"]), 2)
            self.assertEqual(run_node["logs"][0]["state"], "failed")
            self.assertEqual(run_node["logs"][0]["command"], "pytest tests/test_cache.py")
            self.assertEqual(run_node["workerActivity"], {
                "tools": 1, "reads": 1, "searches": 0, "failed": 1, "thinking": 1,
                "latest": "execute pytest tests/test_cache.py",
            })
            self.assertEqual(len(run_node["activity"]), 3)
            self.assertIn("thinking", [e[1] for e in run_node["activity"]])
            self.assertIn("failed", [e[2] for e in run_node["activity"]])
            self.assertEqual(run_node["rounds"][0]["reasoning"], "Checking lock contention on cache.")
            self.assertEqual(run_node["last"], now_ms - 5000)

            done_node = nodes[f"Antigravity:agy:{sub_done}"]
            self.assertEqual(done_node["parent"], f"Orca:{parent_sid}")
            self.assertEqual(done_node["status"], "completed")
            self.assertEqual(done_node["model"], "gemini-4-neon")
            self.assertEqual(done_node["effort"], "high")
            self.assertEqual(done_node["count"], 1)
            self.assertEqual(len(done_node["logs"]), 1)
            self.assertEqual(len(done_node["activity"]), 2)
            self.assertNotIn("reasoning", done_node["rounds"][0])
            self.assertEqual(done_node["rounds"][0]["detail"], "Completed frontend fixes.")

    def test_producer_rows_do_not_pollute_parent_codex_turn(self):
        parent_sid = "01c6c05b-8269-4df1-9a35-dbb889a70494"
        turn_id = "turn-codex"
        sub_id = "01a288d6-38e7-7a10-82e9-b7b0e107a465"
        now_ms = tree.now()

        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            sessions = {
                parent_sid: {
                    "provider": "codex",
                    "conversationName": "Codex Parent",
                    "location": {"workspaceId": "ws::E:/projects/demo"},
                }
            }
            rows = [
                {
                    "session_id": parent_sid, "item_id": turn_id, "ordinal": 1,
                    "kind": "turn", "payload": {"body": {"state": "working", "startedAt": now_ms - 30000}},
                },
                {
                    "session_id": parent_sid, "item_id": "parent-call", "ordinal": 2,
                    "turn_item_id": turn_id, "codex_thread_id": "parent-thread",
                    "kind": "tool-call", "payload": {
                        "observedAt": now_ms - 20000,
                        "body": {"kind": "tool-call", "name": "pwsh", "state": "completed", "input": {"command": "git status"}},
                    },
                },
                {
                    "session_id": parent_sid, "item_id": f"orca:subagent%3A{sub_id}", "ordinal": 3,
                    "turn_item_id": turn_id, "kind": "message", "message_role": "system",
                    "payload": {
                        "observedAt": now_ms - 18000,
                        "body": {"kind": "message", "role": "system", "blocks": [{
                            "type": "subagent", "id": sub_id, "label": "worker-a",
                            "state": "working", "startedAt": now_ms - 18000, "model": "gpt-6.3-astra",
                        }]},
                    },
                },
                # Codex subagent row WITH turn_item_id set to parent's turn AND producer_agent_id set
                {
                    "session_id": parent_sid, "item_id": "sub-call", "ordinal": 4,
                    "turn_item_id": turn_id, "codex_thread_id": sub_id,
                    "kind": "tool-call", "producer_agent_id": sub_id,
                    "payload": {
                        "observedAt": now_ms - 5000,
                        "body": {"kind": "tool-call", "name": "read", "state": "completed", "input": {"path": "foo.py"}},
                    },
                },
            ]
            _make_orca_db(base, rows, sessions)

            with patch.dict("os.environ", {"ORCA_USER_DATA_PATH": str(base)}):
                turns, _, native, _ = tree.orca({parent_sid})

            self.assertEqual(turns[turn_id]["thread"], "parent-thread")
            self.assertEqual(turns[turn_id]["count"], 1)
            self.assertIn(sub_id, native)
            _, _, sub = native[sub_id]
            self.assertEqual(sub["count"], 1)
            self.assertEqual(sub["workerActivity"]["reads"], 1)


if __name__ == "__main__":
    unittest.main()
