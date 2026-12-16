"""Open only known local sessions. Never accept a URL, path or script from the panel."""
from pathlib import Path
import base64
import json
import os
import re
import subprocess
import time
import threading
import atexit

import dsh


def registered(scheme):
    if os.name != "nt":
        return False
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, scheme) as key:
            winreg.QueryValueEx(key, "URL Protocol")
            return True
    except OSError:
        return False


def external(node):
    key = node["id"]
    if node["harness"] == "Codex Desktop" and re.fullmatch(r"Codex:codex:[0-9a-fA-F-]{36}",key):
        return "codex://threads/" + key.split(":")[-1]
    if node["source"] == "OpenCode" and re.fullmatch(r"OpenCode:ses_[A-Za-z0-9_-]{1,240}",key):
        return "opencode://session/" + key.split(":")[-1]


def annotate(nodes):
    schemes = {name for name in ("codex", "opencode") if registered(name)}
    for node in nodes:
        url = external(node)
        if url and url.split(":")[0] in schemes:
            node["canOpen"] = True


def tab_spec(key, parts=None):
    if parts is None:
        parts = dsh.profile_parts()
    active = parts.get(("activeWorktreeId",))
    for part,tabs in parts.items():
        if part[0] != "unifiedTabs" or len(part)!=2:
            continue
        for tab in tabs:
            if tab.get("contentType")!="agent-session" or "Orca:"+tab["entityId"]!=key:
                continue
            title = tab.get("customLabel") or tab.get("label")
            if not title:
                return
            worktree=part[1]
            same=sorted([t for t in tabs if (t.get("customLabel") or t.get("label"))==title],
                        key=lambda t:t.get("sortOrder") or 0)
            if len({t.get("groupId") for t in same})>1:
                return
            unique = sum(1 for k,rows in parts.items() if k[0]=="unifiedTabs"
                         for t in rows if (t.get("customLabel") or t.get("label"))==title)==1
            return dict(title=title, workspaceId=worktree, switchProject=active!=worktree, unique=unique,
                        count=len(same), index=same.index(tab))


_helper = None


def warm():
    global _helper
    if os.name != "nt" or (_helper and _helper.poll() is None):
        return
    exe=Path(os.environ["SystemRoot"])/"System32/WindowsPowerShell/v1.0/powershell.exe"
    script=Path(__file__).with_name("focus-tab.ps1")
    _helper=subprocess.Popen([str(exe),"-NoProfile","-NonInteractive","-File",str(script)],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
        creationflags=subprocess.CREATE_NO_WINDOW)


@atexit.register
def stop():
    if _helper and _helper.poll() is None:
        _helper.kill()
        _helper.wait(timeout=1)


def invoke(spec, probe=False):
    warm()
    helper=_helper
    encoded=base64.b64encode(json.dumps(dict(spec,probe=probe)).encode())
    guard=threading.Timer(2.5,helper.kill)
    guard.start()
    try:
        helper.stdin.write(encoded+b"\n")
        helper.stdin.flush()
        return int(helper.stdout.readline())
    except (OSError, ValueError):
        stop()
        return 1
    finally:
        guard.cancel()


def open_node(node, cancelled=None):
    cancelled=cancelled or threading.Event()
    if cancelled.is_set():
        return False
    url=external(node)
    if url and node.get("canOpen"):
        os.startfile(url)
        return True
    key=node["id"]
    if os.name!="nt" or node["source"]!="Orca" or not key.startswith("Orca:"):
        return False
    parts=dsh.profile_parts()
    spec=tab_spec(key,parts)
    if not spec or cancelled.is_set():
        return False
    # The host has already opened the workspace. Wait for its tab strip to mount.
    # Identically named tabs need positive workspace confirmation.
    deadline=time.monotonic()+2.6
    while spec["switchProject"] and not spec["unique"]:
        if cancelled.wait(.04) or time.monotonic()>deadline:
            return False
        spec=tab_spec(key)
        if not spec:
            return False
    for delay in (0,.04,.08,.14,.24,.4):
        if cancelled.wait(delay):
            return False
        code=invoke(spec)
        if code==5:
            return True
        if code==0:
            return confirm(key,spec,cancelled)
        if code!=4:
            return False
    return False


def confirm(key,spec,cancelled):
    deadline=time.monotonic()+2.5
    for delay in (.03,.08,.16):
        if cancelled.wait(delay):
            return False
        if invoke(dict(spec,probe=True))==5:
            return True
    while time.monotonic()<deadline:
        if cancelled.wait(.08):
            return False
        if dsh.active()==key:
            return True
    return False
