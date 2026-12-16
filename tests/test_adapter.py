"""Executable adapter contract. All session records are fictional."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import collect_tree as tree
import dsh
import progress

ROOT = Path(__file__).resolve().parents[1]


def sample(turn, session, parent=None, state="completed"):
    return dict(id=f"demo:{turn}", sid=session, source="Demo", parent=parent,
                title="Example", project="atlas", workspace="/demo/atlas",
                start=turn, last=tree.now(), status=state, model="test-model",
                effort="high", detail="", count=0, logs=[],
                context=dict(usedTokens=40, windowTokens=100))


class AdapterTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        for p in (patch.object(tree, "codex_home", Path(tmp.name)),
                  patch.object(dsh, "active", return_value=None),
                  patch.object(dsh, "D", Path(tmp.name))):
            p.start()
            self.addCleanup(p.stop)

    def test_group_and_link(self):
        data = tree.sessions_tree([sample(1, "root"), sample(2, "root", state="running"),
                                   sample(3, "child", "demo:1")], [])
        self.assertIsNone(data["credits"])
        nodes = {n["id"]: n for n in data["nodes"]}
        self.assertEqual(len(nodes), 2)
        root = nodes["Demo:root"]
        self.assertEqual(root["total"], 2)
        self.assertEqual(root["status"], "running")
        self.assertEqual(root["effort"], "high")
        self.assertEqual(root["context"], {"used": 40, "window": 100})
        self.assertEqual(nodes["Demo:child"]["parent"], root["id"])

    def test_missing_and_cyclic_parents(self):
        rows = [sample(1, "a", "demo:2"), sample(2, "b", "demo:1"), sample(3, "c", "absent")]
        result = tree.sessions_tree(rows, [])["nodes"]
        self.assertEqual(sum(not n["parent"] for n in result), 2)

    def test_unavailable_adapter(self):
        with patch.object(tree, "ADAPTERS", ("missing_test_module",)), patch.object(
                tree, "orca", return_value=({"demo:1": sample(1, "root")}, [], {}, {})):
            data = tree.tree()
        self.assertEqual(len(data["nodes"]), 1)
        self.assertEqual(len(data["warnings"]), 1)

    def test_progress(self):
        rows = progress.tasks_in_order([dict(id="a", title="Build"),
            dict(parent="a", title="Test", status="active", done=[2, 4])], tree.clean)
        self.assertTrue(rows[0]["group"])
        self.assertEqual((rows[1]["level"], rows[1]["progress"]), (1, 0.5))

    def test_dsh_effort_and_missing_metadata(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder)/"sample.json"
            rows = {"timeline": {"val": {"hasTurn": True}},
                    "modelSelection": {"val": {"lastUsed": {
                        "model": "demo", "reasoningEffort": "high"}}}}
            p.write_text(json.dumps({"record": {"identity": {}, "rows": rows}}))
            record = dsh.read(p, tree.clean)
            self.assertEqual(record["effort"], "high")
            self.assertEqual(record["model"], "demo")
            self.assertEqual(record["status"], "unknown")
            dsh.cache.clear()

    def test_session_metrics(self):
        rows = [dict(source="OpenCode", steps=2, decodeTokens=80, decodeMs=1000),
                dict(source="OpenCode", steps=1, decodeTokens=20, decodeMs=3000)]
        self.assertEqual(tree.metrics(rows, {}), dict(steps=3, turns=2, tps=25))
        self.assertEqual(tree.metrics([dict(source="Codex", count=18, decodeMs=0)], {}), {})

    def test_worktree_branch(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            gitdir = root/".git"/"worktrees"/"demo"
            gitdir.mkdir(parents=True)
            worktree = root/"demo"
            worktree.mkdir()
            marker = worktree/".git"
            marker.write_text("gitdir: "+str(gitdir), encoding="utf8")
            (gitdir/"gitdir").write_text(str(marker), encoding="utf8")
            (gitdir/"HEAD").write_text("ref: refs/heads/feature/demo\n")
            self.assertEqual(tree.branch_at(worktree), "feature/demo")
            (gitdir/"HEAD").write_text("a"*40)
            self.assertIsNone(tree.branch_at(worktree))

    def test_languages(self):
        languages = json.loads((ROOT/"languages.js").read_text(encoding="utf8").split("=", 1)[1])
        self.assertEqual(set(languages), set("zh en ja ko ar bn de es fr hi id pt ru tr ur".split()))
        for code, messages in languages.items():
            self.assertEqual(messages.keys(), languages["en"].keys())
            self.assertTrue(all(messages.values()))
            filename = "README.md" if code == "en" else f"README.{code}.md"
            self.assertTrue((ROOT/filename).is_file())
