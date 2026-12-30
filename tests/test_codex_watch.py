import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

import codex_watch


def make_db(path, include_extra=True):
    with closing(sqlite3.connect(path)) as db, db:
        extra = ", source TEXT, thread_source TEXT" if include_extra else ""
        db.execute(
            f"""
            CREATE TABLE threads (
                id TEXT PRIMARY KEY,
                agent_path TEXT,
                agent_nickname TEXT,
                model TEXT,
                rollout_path TEXT,
                created_at_ms INTEGER,
                updated_at_ms INTEGER,
                name TEXT,
                title TEXT,
                originator TEXT,
                cwd TEXT,
                archived INTEGER DEFAULT 0{extra}
            )
            """
        )
        db.execute(
            "CREATE TABLE thread_spawn_edges (child_thread_id TEXT, parent_thread_id TEXT)"
        )
        if include_extra:
            rows = [
                ("u1", None, None, "gpt-6.3-astra", "", 100, 100, "User task", "User task", "Codex Desktop", "E:/proj", 0, "vscode", "user"),
                ("s1", "/root/review_arch", "Hubble", "gpt-6.3-astra", "", 110, 110, None, "", "Codex Desktop", "E:/proj", 0, '{"subagent":{"thread_spawn":{"parent_thread_id":"u1"}}}', "subagent"),
                ("g1", None, None, "codex-auto-review", "", 120, 120, "Guardian review", "Guardian review", "Codex Desktop", "E:/proj", 0, '{"subagent":{"other":"guardian"}}', "guardian_review"),
                ("g2", None, None, "gpt-6.3-astra", "", 130, 130, "Guardian review", "Guardian review", "Codex Desktop", "E:/proj", 0, '{"subagent": {"other": "guardian"}}', "subagent"),
                ("g3", None, None, "gpt-6.3-astra", "", 140, 140, "Other", "Other", "Codex Desktop", "E:/proj", 0, "vscode", "guardian_review"),
            ]
            db.executemany("INSERT INTO threads VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)", rows)
        else:
            rows = [
                ("u1", None, None, "gpt-6.3-astra", "", 100, 100, "User task", "User task", "Codex Desktop", "E:/proj", 0),
                ("g1", None, None, "codex-auto-review", "", 120, 120, "Guardian review", "Guardian review", "Codex Desktop", "E:/proj", 0),
            ]
            db.executemany("INSERT INTO threads VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", rows)
        db.execute("INSERT INTO thread_spawn_edges VALUES ('s1', 'u1')")


class CodexWatchTests(unittest.TestCase):
    def test_excludes_guardian_auto_review_threads_and_keeps_normal_review_subagents(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            make_db(home / "state_5.sqlite", include_extra=True)
            with patch.object(codex_watch, "_HOME", home):
                rows = codex_watch.collect()
            self.assertEqual({r["id"] for r in rows}, {"codex:u1", "codex:s1"})

    def test_excludes_auto_review_model_on_older_schema_without_source_columns(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            make_db(home / "state_5.sqlite", include_extra=False)
            with patch.object(codex_watch, "_HOME", home):
                rows = codex_watch.collect()
            self.assertEqual([r["id"] for r in rows], ["codex:u1"])


if __name__ == "__main__":
    unittest.main()
