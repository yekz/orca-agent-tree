from pathlib import Path
import json
import os
import re
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

import dsh
import dsh_bridge as bridge
import navigation
import collect_tree as tree


def write_json(folder, name, value):
    path = Path(folder) / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")
    return path


class DshBridgeProtocolTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.dir = self.home / "dsh-agent-tree"
        self.dir.mkdir(parents=True)

    def test_missing_status_and_invalid_files_do_not_raise(self):
        self.assertEqual(bridge.status(self.home), dict(state="missing", version=""))
        self.assertEqual(bridge.status(self.home, now=1000), dict(state="missing", version=""))
        for payload in ("not-json", "[]", "null"):
            (self.dir / "status.json").write_text(payload, encoding="utf-8")
            self.assertEqual(bridge.status(self.home), dict(state="incompatible", version=""))

    def test_status_state_ready_offline_incompatible(self):
        now = 1_000_000
        write_json(self.dir, "status.json",
                   dict(v=1, version="0.1.0", ready=True, at=now))
        self.assertEqual(bridge.status(self.home, now=now + 6000),
                         dict(state="ready", version="0.1.0"))
        self.assertEqual(bridge.status(self.home, now=now + 6001),
                         dict(state="offline", version="0.1.0"))
        self.assertEqual(bridge.status(self.home, now=now - 1001),
                         dict(state="offline", version="0.1.0"))
        write_json(self.dir, "status.json",
                   dict(v=1, version="0.1.0", ready=False, at=now))
        self.assertEqual(bridge.status(self.home, now=now),
                         dict(state="offline", version="0.1.0"))
        write_json(self.dir, "status.json",
                   dict(v=2, version="0.1.0", ready=True, at=now))
        self.assertEqual(bridge.status(self.home, now=now),
                         dict(state="incompatible", version="0.1.0"))

    def test_installed_but_not_started_is_offline_not_missing(self):
        manifest = self.home / "profiles" / "desktop" / "node_modules" / "dsh-agent-tree" / "package.json"
        manifest.parent.mkdir(parents=True)
        manifest.write_text(json.dumps(dict(name="dsh-agent-tree", version="0.1.0")), encoding="utf-8")
        self.assertEqual(bridge.status(self.home), dict(state="offline", version="0.1.0"))

    def test_ids_and_parent_validation(self):
        self.assertEqual(bridge.node_id("session-9413ba5e-bdae-48f6-a95b-ae219df15741"),
                         "DSH:dsh:session-9413ba5e-bdae-48f6-a95b-ae219df15741")
        self.assertEqual(bridge.parse_node_id("DSH:dsh:093f1365-f6bd-4c9b-b49f-7f940dea0520"),
                         "093f1365-f6bd-4c9b-b49f-7f940dea0520")
        self.assertIsNone(bridge.node_id(""))
        self.assertIsNone(bridge.node_id("bad id"))
        self.assertIsNone(bridge.node_id("../escape"))
        self.assertIsNone(bridge.node_id("https://example.test/x"))
        self.assertIsNone(bridge.node_id("a\nb"))
        self.assertIsNone(bridge.parse_node_id("DSH:dsh:.."))
        self.assertEqual(bridge.parse_parent(None), (None, True))
        self.assertEqual(bridge.parse_parent("DSH:dsh:abc"), ("abc", True))
        self.assertEqual(bridge.parse_parent("abc"), ("abc", True))
        self.assertEqual(bridge.parse_parent("DSH:dsh:a b"), (None, False))

    def test_request_shape_and_atomic_replace(self):
        now = 1_700_000_000_000
        request = bridge.write_request(self.home, "abc-123", "parent-456", now=now)
        self.assertEqual(set(request), {"v", "nonce", "at", "sessionId", "parentId"})
        self.assertEqual(request["v"], 1)
        self.assertEqual(request["at"], now)
        self.assertEqual(request["sessionId"], "abc-123")
        self.assertEqual(request["parentId"], "parent-456")
        self.assertRegex(request["nonce"], r"^[0-9a-f]{32}$")
        stored = json.loads((self.dir / "request.json").read_text(encoding="utf-8"))
        self.assertEqual(stored, request)
        self.assertEqual(list(self.dir.glob("*.tmp")), [])
        self.assertIsNone(bridge.write_request(self.home, "bad id"))
        self.assertIsNone(bridge.write_request(self.home, "ok", "bad parent"))

    def test_response_validation_strict(self):
        nonce = "a" * 32
        good = dict(v=1, nonce=nonce, ok=True, sessionId="target", error=None)
        self.assertEqual(bridge.parse_response(good, nonce),
                         dict(v=1, nonce=nonce, ok=True, sessionId="target", error=None))
        for bad in (
            dict(good, v=2),
            dict(good, nonce="A" * 32),
            dict(good, nonce="a" * 31),
            dict(good, ok="true"),
            dict(good, sessionId=None),
            dict(good, error="oops"),
            dict(good, ok=False, sessionId=None, error=None),
            dict(good, ok=False, sessionId="other", error=None),
            dict(good, error="Bad Upper"),
        ):
            self.assertIsNone(bridge.parse_response(bad, nonce), bad)
        fail = dict(v=1, nonce=nonce, ok=False, sessionId=None, error="unknown-session")
        self.assertEqual(bridge.parse_response(fail, nonce), fail)

    def test_read_response_requires_matching_nonce_and_valid_shape(self):
        nonce = "c" * 32
        write_json(self.dir, "response.json",
                   dict(v=1, nonce="d" * 32, ok=True, sessionId="other", error=None))
        self.assertIsNone(bridge.read_response(self.home, nonce))
        write_json(self.dir, "response.json",
                   dict(v=1, nonce=nonce, ok=True, sessionId="target", error=None))
        self.assertEqual(bridge.read_response(self.home, nonce)["sessionId"], "target")

    def test_wait_response_success_failure_timeout_and_cancel(self):
        nonce = "b" * 32
        def writer():
            time.sleep(0.05)
            write_json(self.dir, "response.json",
                       dict(v=1, nonce=nonce, ok=True, sessionId="target", error=None))
        thread = threading.Thread(target=writer)
        thread.start()
        result = bridge.wait_response(self.home, nonce, timeout=0.5)
        thread.join()
        self.assertEqual((result["ok"], result["sessionId"], result["error"]),
                         (True, "target", None))
        write_json(self.dir, "response.json",
                   dict(v=1, nonce=nonce, ok=False, sessionId=None, error="archived"))
        result = bridge.wait_response(self.home, nonce, timeout=0.2)
        self.assertEqual((result["ok"], result["sessionId"], result["error"]),
                         (False, None, "archived"))
        (self.dir / "response.json").unlink()
        result = bridge.wait_response(self.home, "e" * 32, timeout=0.05, poll=0.01)
        self.assertEqual((result["ok"], result["error"]), (False, "stale"))
        cancelled = threading.Event()
        cancelled.set()
        result = bridge.wait_response(self.home, nonce, timeout=1, cancelled=cancelled)
        self.assertFalse(result["ok"])

    def test_navigate_does_not_write_when_offline_or_incompatible(self):
        result = bridge.navigate(self.home, "abc", timeout=0.05)
        self.assertEqual(result["error"], "not-ready")
        self.assertFalse((self.dir / "request.json").exists())
        write_json(self.dir, "status.json", dict(v=1, version="0.1.0", ready=True, at=0))
        result = bridge.navigate(self.home, "abc", timeout=0.05, now=10_000)
        self.assertEqual(result["error"], "not-ready")

    def test_navigate_rejects_mismatched_success_and_times_out(self):
        now = 10_000
        write_json(self.dir, "status.json", dict(v=1, version="0.1.0", ready=True, at=now))
        nonce = "f" * 32
        write_json(self.dir, "response.json",
                   dict(v=1, nonce=nonce, ok=True, sessionId="other", error=None))
        result = bridge.navigate(self.home, "target", None, timeout=0.1, now=now, nonce=nonce)
        self.assertEqual((result["ok"], result["error"]), (False, "current-mismatch"))
        write_json(self.dir, "response.json",
                   dict(v=1, nonce=nonce, ok=True, sessionId="target", error=None))
        result = bridge.navigate(self.home, "target", None, timeout=0.1, now=now, nonce=nonce)
        self.assertEqual((result["ok"], result["sessionId"], result["error"]),
                         (True, "target", None))

    def test_wait_online_stops_for_incompatible_and_waits_for_ready(self):
        now = 10_000
        write_json(self.dir, "status.json", dict(v=2, version="x", ready=True, at=now))
        self.assertFalse(bridge.wait_online(self.home, timeout=1, poll=0.01, now=now))
        (self.dir / "status.json").unlink()
        def writer():
            time.sleep(0.04)
            write_json(self.dir, "status.json", dict(v=1, version="0.1.0", ready=True, at=now))
        thread = threading.Thread(target=writer)
        thread.start()
        self.assertTrue(bridge.wait_online(self.home, timeout=0.5, poll=0.01, now=now))
        thread.join()


class DshNavigationTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.dir = self.home / "dsh-agent-tree"
        self.dir.mkdir(parents=True)
        self.exe = self.home / "DeepSeek Harness.exe"
        self.exe.write_bytes(b"")

    def test_annotate_dsh_canopen_and_bridge_state_without_install(self):
        nodes = [
            dict(id="DSH:dsh:093f1365-f6bd-4c9b-b49f-7f940dea0520", source="DSH", parent=None),
            dict(id="DSH:dsh:session-9413ba5e-bdae-48f6-a95b-ae219df15741", source="DSH",
                 parent="DSH:dsh:093f1365-f6bd-4c9b-b49f-7f940dea0520"),
            dict(id="DSH:dsh:bad id", source="DSH", parent=None),
            dict(id="DSH:dsh:x", source="DSH", parent="bad parent"),
            dict(id="Orca:1", source="Orca"),
        ]
        with patch.object(navigation, "dsh_command", return_value=self.exe):
            state = navigation.annotate(nodes, self.home)
        self.assertEqual(state, dict(state="missing", version=""))
        self.assertTrue(nodes[0]["canOpen"])
        self.assertTrue(nodes[1]["canOpen"])
        self.assertNotIn("canOpen", nodes[2])
        self.assertNotIn("canOpen", nodes[3])
        self.assertNotIn("canOpen", nodes[4])

    def test_annotate_never_marks_canopen_when_exe_missing(self):
        node = dict(id="DSH:dsh:abc", source="DSH", parent=None)
        with patch.object(navigation, "dsh_command", return_value=None):
            self.assertEqual(navigation.annotate([node], self.home)["state"], "missing")
        self.assertNotIn("canOpen", node)

    def test_open_dsh_launches_waits_bridge_and_verifies_selected_id(self):
        now = int(time.time() * 1000)
        write_json(self.dir, "status.json", dict(v=1, version="0.1.0", ready=True, at=now))
        node = dict(id="DSH:dsh:target", source="DSH", parent=None, canOpen=True)
        seen = {}
        def navigate(base, session_id, parent_id, timeout, cancelled, **kw):
            request = bridge.write_request(base, session_id, parent_id, nonce="a" * 32)
            seen.update(base=base, session_id=session_id, parent_id=parent_id,
                        request=request, timeout=timeout)
            return bridge._failure(request["nonce"], "not-ready")
        with patch.object(navigation, "dsh_app", return_value=self.exe), \
             patch.object(navigation, "show_antigravity", return_value=123), \
             patch.object(navigation, "dsh_foreground", return_value=True), \
             patch.object(bridge, "navigate", side_effect=navigate), \
             patch.object(dsh, "D", self.home):
            # The mocked navigate returns failure on purpose; navigation still
            # verifies the response file rather than trusting launch alone.
            self.assertFalse(navigation.open_node(node, threading.Event()))
        self.assertEqual(seen["session_id"], "target")
        self.assertIsNone(seen["parent_id"])
        self.assertLessEqual(seen["timeout"], 10)

    def test_open_dsh_success_requires_exact_target_and_window(self):
        now = int(time.time() * 1000)
        write_json(self.dir, "status.json", dict(v=1, version="0.1.0", ready=True, at=now))
        node = dict(id="DSH:dsh:target", source="DSH",
                    parent="DSH:dsh:parent", canOpen=True)
        result = {}
        def navigate(base, session_id, parent_id, timeout, cancelled, **kw):
            result.update(session_id=session_id, parent_id=parent_id)
            return dict(v=1, nonce="a" * 32, ok=True, sessionId="target", error=None)
        with patch.object(navigation, "dsh_app", return_value=self.exe), \
             patch.object(navigation, "show_antigravity", return_value=123), \
             patch.object(navigation, "dsh_foreground", return_value=True), \
             patch.object(bridge, "navigate", side_effect=navigate), \
             patch.object(dsh, "D", self.home):
            self.assertTrue(navigation.open_node(node, threading.Event()))
        self.assertEqual(result, dict(session_id="target", parent_id="parent"))

    def test_open_dsh_rejects_incompatible_missing_or_unfocused(self):
        node = dict(id="DSH:dsh:target", source="DSH", parent=None, canOpen=True)
        write_json(self.dir, "status.json", dict(v=2, version="x", ready=True, at=0))
        with patch.object(navigation, "dsh_app", return_value=self.exe), \
             patch.object(navigation, "show_antigravity") as show, \
             patch.object(dsh, "D", self.home):
            self.assertFalse(navigation.open_node(node, threading.Event()))
            show.assert_not_called()
        (self.dir / "status.json").unlink()
        with patch.object(navigation, "dsh_app", return_value=self.exe), \
             patch.object(navigation, "show_antigravity", return_value=False), \
             patch.object(dsh, "D", self.home):
            self.assertFalse(navigation.open_node(node, threading.Event()))

    def test_open_dsh_waits_for_not_started_installed_plugin(self):
        manifest = self.home / "profiles" / "desktop" / "node_modules" / "dsh-agent-tree" / "package.json"
        manifest.parent.mkdir(parents=True)
        manifest.write_text(json.dumps(dict(name="dsh-agent-tree", version="0.1.0")), encoding="utf-8")
        node = dict(id="DSH:dsh:target", source="DSH", parent=None, canOpen=True)
        now = int(time.time() * 1000)
        def navigate(base, session_id, parent_id, timeout, cancelled, **kw):
            return dict(v=1, nonce="a" * 32, ok=True, sessionId="target", error=None)
        def show(exe, cancelled, timeout=6):
            write_json(self.dir, "status.json", dict(v=1, version="0.1.0", ready=True, at=now))
            return 77
        with patch.object(navigation, "dsh_app", return_value=self.exe), \
             patch.object(navigation, "show_antigravity", side_effect=show), \
             patch.object(navigation, "dsh_foreground", return_value=True), \
             patch.object(bridge, "navigate", side_effect=navigate), \
             patch.object(dsh, "D", self.home):
            self.assertEqual(bridge.status(self.home)["state"], "offline")
            self.assertTrue(navigation.open_node(node, threading.Event()))

    def test_open_dsh_requires_foreground_after_navigation(self):
        now = int(time.time() * 1000)
        write_json(self.dir, "status.json", dict(v=1, version="0.1.0", ready=True, at=now))
        node = dict(id="DSH:dsh:target", source="DSH", parent=None, canOpen=True)
        def navigate(base, session_id, parent_id, timeout, cancelled, **kw):
            return dict(v=1, nonce="a" * 32, ok=True, sessionId="target", error=None)
        with patch.object(navigation, "dsh_app", return_value=self.exe), \
             patch.object(navigation, "show_antigravity", return_value=123), \
             patch.object(navigation, "dsh_foreground", side_effect=[True, False]), \
             patch.object(bridge, "navigate", side_effect=navigate), \
             patch.object(dsh, "D", self.home):
            self.assertFalse(navigation.open_node(node, threading.Event()))
        with patch.object(navigation, "dsh_app", return_value=self.exe), \
             patch.object(navigation, "show_antigravity", return_value=123), \
             patch.object(navigation, "dsh_foreground", return_value=False), \
             patch.object(bridge, "navigate") as nav, \
             patch.object(dsh, "D", self.home):
            self.assertFalse(navigation.open_node(node, threading.Event()))
            nav.assert_not_called()
        self.assertLess(navigation.DSH_CONTROL_TIMEOUT, 10)

    def test_dsh_command_registry_parsing_never_accepts_scripts(self):
        class Key:
            def __enter__(self): return self
            def __exit__(self, *a): return False
        fake = self.exe
        for value, expected in (
            (f'"{fake}" "%1"', fake),
            (f'{fake} "%1"', None),
            ('"C:\\Windows\\System32\\cmd.exe" /c whoami', None),
            ('dsh.exe "%1"', None),
            ('"relative\\dsh.exe" "%1"', None),
        ):
            with patch("os.name", "nt"), \
                 patch("winreg.OpenKey", return_value=Key()), \
                 patch("winreg.QueryValueEx", return_value=(value, 1)):
                got = navigation.dsh_command()
            if expected is None:
                self.assertIsNone(got, value)
            else:
                self.assertEqual(got, expected)

    def test_dsh_node_id_keeps_raw_parent_id(self):
        rows = {}
        with patch.object(dsh, "D", self.home), \
             patch.object(tree, "codex_home", self.home), \
             patch.object(dsh, "active", return_value=None), \
             patch.object(tree, "orca", return_value=({}, [], {}, {})), \
             patch.object(tree, "ADAPTERS", (), create=True):
            items = [(dict(id="dsh:child", source="DSH", parent="DSH:dsh:parent", parentRaw="parent"),
                      None)]
            # Directly exercise dsh.read through a synthetic projection file.
            proj = (self.home / "storages" / "session_projcache" / "sessions")
            proj.mkdir(parents=True)
            sid = "11111111-1111-4111-8111-111111111111"
            (self.home / "sessions" / "ws" / sid).mkdir(parents=True)
            record = dict(record=dict(
                identity=dict(cwd="E:/demo", parentSession="22222222-2222-4222-8222-222222222222"),
                rows=dict(
                    timeline=dict(val=dict(hasTurn=True)),
                    subagentCatalog=dict(val=dict(head=dict(values=[dict(childId="33333333-3333-4333-8333-333333333333", label="child")]))),
                ),
            ))
            (proj / (sid + ".json")).write_text(json.dumps(record), encoding="utf-8")
            dsh.cache.clear()
            rows, errors = dsh.sessions(lambda value: value)
            self.assertEqual(errors, 0)
            self.assertEqual(rows[0]["id"], "dsh:" + sid)
            self.assertEqual(rows[0]["parentRaw"], "22222222-2222-4222-8222-222222222222")

    def test_snapshot_has_dshbridge_top_level(self):
        with patch.object(tree, "orca", return_value=({}, [], {}, {})), \
             patch.object(tree, "ADAPTERS", ()), \
             patch.object(dsh, "sessions", return_value=([], 0)), \
             patch.object(dsh, "profile_parts", return_value={}), \
             patch.object(dsh, "active", return_value=None), \
             patch.object(dsh, "quota", return_value=None), \
             patch.object(dsh, "D", self.home), \
             patch.object(tree, "codex_home", self.home), \
             patch.object(tree.bot_watch, "attach"), \
             patch.object(tree.bot_watch, "items", side_effect=lambda data, base, clean: data):
            # tree() calls bot_watch.items; patch only the heavy I/O via
            # synthetic profile absence instead of real user data.
            data = tree.tree()
        self.assertEqual(data["dshBridge"], dict(state="missing", version=""))


if __name__ == "__main__":
    unittest.main()
