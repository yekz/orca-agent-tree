"""Open only known local sessions. Never accept a URL, path or script from the panel."""
from pathlib import Path
import base64
import json
import os
import re
import shutil
import subprocess
import sys
import time
import threading
import atexit

import dsh
import dsh_bridge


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
    if node.get("harness") == "Codex Desktop" and re.fullmatch(r"Codex:codex:[0-9a-fA-F-]{36}",key):
        return "codex://threads/" + key.split(":")[-1]
    if node.get("source") == "OpenCode" and re.fullmatch(r"OpenCode:ses_[A-Za-z0-9_-]{1,240}",key):
        return "opencode://session/" + key.split(":")[-1]
    if node.get("source") == "Qoder" and re.fullmatch(r"Qoder:qoder:[0-9a-fA-F-]{36}",key):
        return "qoder://chat/open?sessionId=" + key.split(":")[-1]
    if node.get("source") == "Qoder CN" and re.fullmatch(r"Qoder CN:qoder-cn:[0-9a-fA-F-]{36}",key):
        return "qoder-cn://chat/open?sessionId=" + key.split(":")[-1]


def clean_env():
    """Drop Electron/Bun switches inherited from the Orca worker.

    Launching a desktop Electron app with ELECTRON_RUN_AS_NODE=1 makes it
    start as plain Node and exit without a window.
    """
    env = os.environ.copy()
    for key in ("ELECTRON_RUN_AS_NODE", "BUN_BE_BUN"):
        env.pop(key, None)
    return env


def launch_external(target):
    """Open a URL or executable with the user's desktop shell and a clean env."""
    env = clean_env()
    if os.name == "nt":
        comspec = os.environ.get("ComSpec") or "cmd.exe"
        subprocess.Popen([comspec, "/d", "/c", "start", "", str(target)],
                         env=env, close_fds=True,
                         creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        return True
    program = "open" if sys.platform == "darwin" else "xdg-open"
    subprocess.Popen([program, str(target)], env=env, close_fds=True)
    return True


def trae_cli():
    """Locate the TRAE CLI launcher without running it."""
    if os.name != "nt":
        return None
    exe = shutil.which("traecli") or shutil.which("traecli.cmd")
    if not exe:
        base = os.getenv("LOCALAPPDATA")
        if base and Path(base).is_absolute():
            candidate = Path(base) / "Programs" / "TraeCLI" / "bin" / "traecli.cmd"
            if candidate.is_file():
                exe = str(candidate)
    if not exe:
        return None
    path = Path(exe)
    return path if path.is_file() else None


def trae_session(node):
    if node.get("source") != "Trae":
        return None
    match = re.fullmatch(r"Trae:trae:([A-Za-z0-9_.-]{1,200})", str(node.get("id") or ""))
    return match.group(1) if match else None


def open_trae(node, cancelled=None):
    """Resume a Trae CLI session in a new console window."""
    sid = trae_session(node)
    exe = trae_cli()
    if not sid or not exe or (cancelled and cancelled.is_set()):
        return False
    # traecli.cmd only forwards to the sibling traex.exe; prefer it directly.
    program = exe
    if exe.suffix.lower() in (".cmd", ".bat"):
        native = exe.with_name("traex.exe")
        if native.is_file():
            program = native
    argv = [str(program), "resume", sid]
    if program == exe:
        comspec = os.environ.get("ComSpec") or "cmd.exe"
        argv = [comspec, "/d", "/c", str(program), "resume", sid]
    workspace = node.get("workspace")
    cwd = workspace if isinstance(workspace, str) and os.path.isdir(workspace) else None
    subprocess.Popen(argv, cwd=cwd, env=clean_env(), close_fds=True,
                     creationflags=getattr(subprocess, "CREATE_NEW_CONSOLE", 0))
    return True


def antigravity_app(node):
    if os.name != "nt" or node.get("source") != "Antigravity" or node.get("parent") or node.get("harness") == "Orca":
        return None
    if not re.fullmatch(r"Antigravity:agy:[0-9a-fA-F-]{36}", node["id"]):
        return None
    base = os.getenv("LOCALAPPDATA")
    if base and Path(base).is_absolute():
        exe = Path(base) / "Programs" / "antigravity" / "Antigravity.exe"
        if exe.is_file():
            return exe


def show_antigravity(exe, cancelled, timeout=6):
    # Restore the existing main window before asking Electron to activate it.
    import ctypes
    from ctypes import wintypes as w
    user = ctypes.WinDLL("user32")
    kernel = ctypes.WinDLL("kernel32")
    kernel.OpenProcess.restype = w.HANDLE
    user.GetForegroundWindow.restype = w.HWND
    windows = []

    @ctypes.WINFUNCTYPE(w.BOOL, w.HWND, w.LPARAM)
    def find(hwnd, _):
        handle = w.HWND(hwnd)
        if not user.IsWindowVisible(handle) or not user.GetWindowTextLengthW(handle):
            return True
        pid = w.DWORD()
        user.GetWindowThreadProcessId(handle, ctypes.byref(pid))
        proc = kernel.OpenProcess(0x1000, False, pid)
        if proc:
            try:
                path = ctypes.create_unicode_buffer(32768)
                size = w.DWORD(len(path))
                if kernel.QueryFullProcessImageNameW(w.HANDLE(proc), 0, path, ctypes.byref(size)) and Path(path.value) == exe:
                    windows.append((handle,pid.value))
                    return False
            finally:
                kernel.CloseHandle(w.HANDLE(proc))
        return True

    def activate(hwnd):
        if user.SetForegroundWindow(hwnd):
            return
        # A worker launched by Orca does not own the foreground input queue.
        # Only borrow it while Orca itself is foreground, and always detach.
        foreground = w.HWND(user.GetForegroundWindow())
        pid = w.DWORD()
        owner = user.GetWindowThreadProcessId(foreground, ctypes.byref(pid))
        proc = kernel.OpenProcess(0x1000, False, pid)
        if not proc:
            return
        try:
            path = ctypes.create_unicode_buffer(32768)
            size = w.DWORD(len(path))
            if not kernel.QueryFullProcessImageNameW(w.HANDLE(proc), 0, path, ctypes.byref(size)) or Path(path.value).name.lower() != "orca.exe":
                return
        finally:
            kernel.CloseHandle(w.HANDLE(proc))
        current = kernel.GetCurrentThreadId()
        if owner and owner != current and user.AttachThreadInput(current, owner, True):
            try:
                if user.GetForegroundWindow() == foreground.value:
                    user.BringWindowToTop(hwnd)
                    user.SetForegroundWindow(hwnd)
            finally:
                user.AttachThreadInput(current, owner, False)

    deadline = time.monotonic() + max(0.0, timeout)
    launched = False
    while not cancelled.is_set():
        windows.clear()
        user.EnumWindows(find, 0)
        if windows:
            hwnd, process_id = windows[0]
            if user.IsIconic(hwnd):
                user.ShowWindowAsync(hwnd, 9)
            if user.GetForegroundWindow() != hwnd.value:
                activate(hwnd)
            if user.GetForegroundWindow() == hwnd.value and not user.IsIconic(hwnd):
                return process_id
        if not launched:
            launch_external(str(exe))
            launched = True
        if time.monotonic() >= deadline:
            break
        cancelled.wait(.15)
    return False


def dsh_foreground(exe):
    """Confirm the current foreground window belongs to the DSH executable."""
    if os.name != "nt" or not exe:
        return False
    import ctypes
    from ctypes import wintypes as w
    user = ctypes.WinDLL("user32")
    kernel = ctypes.WinDLL("kernel32")
    kernel.OpenProcess.restype = w.HANDLE
    user.GetForegroundWindow.restype = w.HWND
    hwnd = w.HWND(user.GetForegroundWindow())
    if not hwnd or user.IsIconic(hwnd):
        return False
    pid = w.DWORD()
    user.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    if not pid.value:
        return False
    proc = kernel.OpenProcess(0x1000, False, pid)
    if not proc:
        return False
    try:
        path = ctypes.create_unicode_buffer(32768)
        size = w.DWORD(len(path))
        if not kernel.QueryFullProcessImageNameW(w.HANDLE(proc), 0, path, ctypes.byref(size)):
            return False
        return Path(path.value) == exe
    finally:
        kernel.CloseHandle(w.HANDLE(proc))


def dsh_command():
    """Read only the executable path registered for the local dsh: handler."""
    if os.name != "nt":
        return None
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, r"dsh\shell\open\command") as key:
            command, _ = winreg.QueryValueEx(key, "")
    except OSError:
        return None
    if not isinstance(command, str):
        return None
    match = re.match(r'^\s*"([^"]+)"', command)
    if not match:
        match = re.match(r'^\s*([^\s"]+\.exe)(?:\s|$)', command, re.I)
    if not match:
        return None
    exe = Path(match.group(1))
    if (not exe.is_absolute() or exe.suffix.lower() != ".exe"
            or exe.name.lower() != "deepseek harness.exe"):
        return None
    return exe if exe.is_file() else None


def dsh_app(node):
    if node.get("source") != "DSH":
        return None
    if dsh_bridge.parse_node_id(node.get("id")) is None:
        return None
    return dsh_command()


def dsh_parent(node):
    """Return (raw parent id or None, ok) for a DSH tree node."""
    raw_parent = node.get("parentRaw")
    if isinstance(raw_parent, str):
        return (raw_parent, True) if dsh_bridge.valid_id(raw_parent) else (None, False)
    parent = node.get("parent")
    if parent is None:
        return None, True
    raw = dsh_bridge.parse_node_id(parent)
    if raw is not None:
        return raw, True
    if isinstance(parent, str) and parent.startswith("Orca:"):
        return None, True
    return dsh_bridge.parse_parent(parent)


def annotate(nodes, base=None):
    schemes = {name for name in ("codex", "opencode", "qoder", "qoder-cn") if registered(name)}
    bridge = dsh_bridge.status(base)
    exe = dsh_command()
    for node in nodes:
        if antigravity_app(node):
            node.update(canOpen=True, desktopLink=True)
            continue
        if node.get("source") == "DSH":
            valid = exe and dsh_bridge.parse_node_id(node.get("id"))
            parent, ok = dsh_parent(node)
            if valid and ok and parent != dsh_bridge.parse_node_id(node.get("id")):
                node["canOpen"] = True
            continue
        if node.get("source") == "Trae":
            if trae_session(node) and trae_cli():
                node["canOpen"] = True
            continue
        url = external(node)
        if url and url.split(":")[0] in schemes:
            node["canOpen"] = True
    return bridge


DSH_CONTROL_TIMEOUT = 8.3


def open_dsh(node, cancelled):
    raw = dsh_bridge.parse_node_id(node.get("id"))
    if raw is None:
        return False
    parent, ok = dsh_parent(node)
    if not ok or parent == raw:
        return False
    exe = dsh_app(node)
    if not exe:
        return False
    base = getattr(dsh, "D", None)
    deadline = time.monotonic() + DSH_CONTROL_TIMEOUT
    if dsh_bridge.status(base)["state"] == "incompatible":
        return False
    # Reuse the Antigravity window activation path; it launches only if no
    # matching main window exists and returns only once the window is foreground.
    pid = show_antigravity(exe, cancelled, min(6.8, DSH_CONTROL_TIMEOUT))
    if not pid or cancelled.is_set():
        return False
    if not dsh_foreground(exe):
        return False
    if not dsh_bridge.is_online(base):
        remaining = deadline - time.monotonic()
        if remaining <= 0.25:
            return False
        if not dsh_bridge.wait_online(base, timeout=min(2.0, remaining - 0.25),
                                      cancelled=cancelled):
            return False
    remaining = deadline - time.monotonic()
    if remaining <= 0 or cancelled.is_set():
        return False
    response = dsh_bridge.navigate(base, raw, parent, timeout=min(2.6, remaining),
                                   cancelled=cancelled)
    if cancelled.is_set():
        return False
    return (response.get("ok") is True and response.get("sessionId") == raw
            and response.get("error") is None and dsh_foreground(exe))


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
    if node.get("source") == "DSH":
        return open_dsh(node, cancelled) if node.get("canOpen") else False
    if node.get("source") == "Trae":
        return open_trae(node, cancelled) if node.get("canOpen") else False
    if node.get("canOpen") and node.get("desktopLink"):
        exe = antigravity_app(node)
        if not exe:
            return False
        pid = show_antigravity(exe, cancelled)
        if not pid:
            return False
        spec = dict(conversation=node["id"].split(":")[-1],pid=pid)
        sent = False
        for delay in (0,.12,.25,.5,.8):
            if cancelled.wait(delay):
                return False
            code = invoke(spec, probe=sent)
            if code == 5:
                return True
            if code == 0:
                sent = True
        return False
    url=external(node)
    if url and node.get("canOpen"):
        return launch_external(url)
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
