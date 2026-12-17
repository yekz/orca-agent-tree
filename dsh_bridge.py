"""Local file IPC client for the optional dsh-agent-tree DSH plugin (protocol v1).

Only the three fixed JSON files in DSH_HOME/dsh-agent-tree are read or written.
No sockets, ports, commands, arbitrary paths, credentials or chat text.
"""
from pathlib import Path
import json
import math
import os
import re
import secrets
import stat
import time


PROTOCOL = 1
STATUS_MAX_AGE_MS = 6000
REQUEST_MAX_AGE_MS = 8000
CLOCK_SKEW_MS = 1000
STATE_DIR_NAME = "dsh-agent-tree"
STATUS_FILE = "status.json"
REQUEST_FILE = "request.json"
RESPONSE_FILE = "response.json"
MAX_STATUS_BYTES = 4096
MAX_JSON_BYTES = 16 * 1024

PREFIX = "DSH:dsh:"
NONCE_RE = re.compile(r"^[0-9a-f]{32}$")
# DSH native ids include UUIDs and session-<uuid> forms; keep raw values
# strictly identifier-like so they cannot encode commands, paths or URLs.
ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,199}$")
ERROR_RE = re.compile(r"^[a-z][a-z0-9-]{0,63}$")

BAD_REQUEST = "bad-request"
STALE = "stale"
REPLAY = "replay"
SUPERSEDED = "superseded"
UNKNOWN_SESSION = "unknown-session"
INVALID_PARENT = "invalid-parent"
ARCHIVED = "archived"
OPEN_FAILED = "open-failed"
CURRENT_MISMATCH = "current-mismatch"
NOT_READY = "not-ready"
INTERNAL = "internal"


def _now_ms(now=None):
    if now is None:
        return int(time.time() * 1000)
    if callable(now):
        return int(now())
    return int(now)


def dsh_home(base=None):
    if base is not None:
        return Path(base)
    home = os.getenv("DSH_HOME")
    if home:
        return Path(home)
    return Path.home() / ".dsh"


def state_dir(base=None):
    """Return the fixed state directory DSH_HOME/dsh-agent-tree."""
    return dsh_home(base) / STATE_DIR_NAME


def valid_id(value):
    return isinstance(value, str) and ID_RE.fullmatch(value) is not None


def node_id(raw):
    return PREFIX + raw if valid_id(raw) else None


def parse_node_id(value):
    if not isinstance(value, str) or not value.startswith(PREFIX):
        return None
    raw = value[len(PREFIX):]
    return raw if valid_id(raw) else None


def parse_parent(value):
    """Convert a tree parent reference to raw parentId or None.

    Returns (parent_id, ok). A malformed parent is rejected rather than
    silently downgraded to null.
    """
    if value is None:
        return None, True
    raw = parse_node_id(value)
    if raw is None and valid_id(value):
        raw = value
    if raw is None:
        return None, False
    return raw, True


def _read_fixed_json(folder, name, limit):
    path = folder / name
    try:
        info = os.lstat(path)
    except FileNotFoundError:
        return "missing", None
    except OSError:
        return "error", None
    if not stat.S_ISREG(info.st_mode) or info.st_size > limit:
        return "error", None
    try:
        with path.open("rb") as stream:
            data = stream.read(limit + 1)
    except OSError:
        return "error", None
    if len(data) > limit:
        return "error", None
    try:
        text = data.decode("utf-8-sig")
        return "ok", json.loads(text)
    except (UnicodeDecodeError, ValueError):
        return "error", None


def _parse_status(raw):
    if not isinstance(raw, dict):
        return None
    if type(raw.get("v")) is not int or raw.get("v") != PROTOCOL:
        return None
    version = raw.get("version")
    if not isinstance(version, str) or not 1 <= len(version) <= 64:
        return None
    ready = raw.get("ready")
    if type(ready) is not bool:
        return None
    at = raw.get("at")
    if type(at) not in (int, float) or not math.isfinite(at) or at < 0:
        return None
    return dict(v=PROTOCOL, version=version, ready=ready, at=at)


def status(base=None, now=None):
    """Return snapshot state {state, version} for the bridge.

    missing      status.json is absent (companion plugin not installed/running)
    incompatible status.json exists but does not implement protocol v1
    offline      valid status is stale (older than 6s) or ready is false
    ready        valid v1 status, ready true, and timestamp within 6s
    """
    folder = state_dir(base)
    kind, raw = _read_fixed_json(folder, STATUS_FILE, MAX_STATUS_BYTES)
    if kind == "missing":
        installed = installed_version(folder.parent)
        if installed:
            # The companion is installed but DSH has not started a server yet.
            return dict(state="offline", version=installed)
        return dict(state="missing", version="")
    if kind != "ok":
        return dict(state="incompatible", version="")
    parsed = _parse_status(raw)
    if parsed is None:
        version = ""
        if isinstance(raw, dict) and isinstance(raw.get("version"), str) and len(raw["version"]) <= 64:
            version = raw["version"]
        return dict(state="incompatible", version=version)
    age = _now_ms(now) - parsed["at"]
    if parsed["ready"] and -CLOCK_SKEW_MS <= age <= STATUS_MAX_AGE_MS:
        return dict(state="ready", version=parsed["version"])
    return dict(state="offline", version=parsed["version"])


def installed_version(home):
    """Detect a locally installed companion package without starting DSH."""
    profiles = home / "profiles"
    try:
        entries = list(profiles.iterdir())
    except OSError:
        return ""
    for profile in entries[:16]:
        manifest = profile / "node_modules" / "dsh-agent-tree" / "package.json"
        try:
            info = os.lstat(manifest)
            if not stat.S_ISREG(info.st_mode) or info.st_size > MAX_STATUS_BYTES:
                continue
            data = manifest.read_bytes()
            pkg = json.loads(data.decode("utf-8-sig"))
        except (OSError, UnicodeDecodeError, ValueError):
            continue
        if not isinstance(pkg, dict) or pkg.get("name") != "dsh-agent-tree":
            continue
        version = pkg.get("version")
        return version if isinstance(version, str) and 1 <= len(version) <= 64 else "0.0.0"
    return ""


def is_online(base=None, now=None):
    return status(base, now)["state"] == "ready"


def make_nonce():
    return secrets.token_hex(16)


def make_request(session_id, parent_id=None, now=None, nonce=None):
    if not valid_id(session_id):
        return None
    if parent_id is not None and not valid_id(parent_id):
        return None
    token = make_nonce() if nonce is None else nonce
    if not isinstance(token, str) or not NONCE_RE.fullmatch(token):
        return None
    return {
        "v": PROTOCOL,
        "nonce": token,
        "at": _now_ms(now),
        "sessionId": session_id,
        "parentId": parent_id,
    }


def _atomic_write_json(folder, name, value):
    path = folder / name
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(
        f".{name}.{os.getpid()}.{time.time_ns()}.{secrets.token_hex(4)}.tmp"
    )
    data = (json.dumps(value, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    if hasattr(os, "O_BINARY"):
        flags |= os.O_BINARY
    fd = None
    try:
        fd = os.open(tmp, flags, 0o600)
        with os.fdopen(fd, "wb", closefd=True) as stream:
            fd = None
            stream.write(data)
            stream.flush()
            try:
                os.fsync(stream.fileno())
            except OSError:
                pass
        os.replace(tmp, path)
    except Exception:
        if fd is not None:
            try:
                os.close(fd)
            except OSError:
                pass
        try:
            tmp.unlink()
        except OSError:
            pass
        raise
    return path


def write_request(base=None, session_id=None, parent_id=None, now=None, nonce=None):
    """Atomically write request.json; returns the payload or None if invalid."""
    payload = make_request(session_id, parent_id, now, nonce)
    if payload is None:
        return None
    _atomic_write_json(state_dir(base), REQUEST_FILE, payload)
    return payload


def parse_response(raw, nonce=None):
    if not isinstance(raw, dict):
        return None
    if type(raw.get("v")) is not int or raw.get("v") != PROTOCOL:
        return None
    token = raw.get("nonce")
    if not isinstance(token, str) or not NONCE_RE.fullmatch(token):
        return None
    if nonce is not None and token != nonce:
        return None
    ok = raw.get("ok")
    if type(ok) is not bool:
        return None
    selected = raw.get("sessionId")
    if selected is not None and not valid_id(selected):
        return None
    error = raw.get("error")
    if error is not None and (not isinstance(error, str) or not ERROR_RE.fullmatch(error)):
        return None
    if ok and (selected is None or error is not None):
        return None
    if not ok and error is None:
        return None
    return dict(v=PROTOCOL, nonce=token, ok=ok, sessionId=selected, error=error)


def read_response(base=None, nonce=None):
    kind, raw = _read_fixed_json(state_dir(base), RESPONSE_FILE, MAX_JSON_BYTES)
    if kind != "ok":
        return None
    return parse_response(raw, nonce)


def _failure(nonce, error=STALE):
    return dict(
        v=PROTOCOL,
        nonce=nonce if isinstance(nonce, str) and NONCE_RE.fullmatch(nonce) else "0" * 32,
        ok=False,
        sessionId=None,
        error=error,
    )


def wait_response(base=None, nonce=None, timeout=2.5, cancelled=None, poll=0.05):
    """Poll response.json for the matching nonce until timeout/cancellation."""
    if not isinstance(nonce, str) or not NONCE_RE.fullmatch(nonce):
        return _failure(nonce, BAD_REQUEST)
    deadline = time.monotonic() + max(0.0, timeout)
    while True:
        if cancelled is not None and cancelled.is_set():
            return _failure(nonce, STALE)
        response = read_response(base, nonce)
        if response is not None:
            return response
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            return _failure(nonce, STALE)
        time.sleep(min(poll, remaining))


def wait_online(base=None, timeout=2.0, cancelled=None, poll=0.1, now=None):
    """Wait until status.json reports a fresh ready v1 plugin."""
    deadline = time.monotonic() + max(0.0, timeout)
    while True:
        if cancelled is not None and cancelled.is_set():
            return False
        current = status(base, now)
        if current["state"] == "ready":
            return True
        if current["state"] == "incompatible":
            return False
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            return False
        time.sleep(min(poll, remaining))


def navigate(base=None, session_id=None, parent_id=None, timeout=2.5, cancelled=None, now=None, nonce=None):
    """Send one validated navigation request and wait for its validated response."""
    payload = make_request(session_id, parent_id, now, nonce)
    if payload is None:
        return _failure(nonce, BAD_REQUEST)
    if not is_online(base, now):
        return _failure(payload["nonce"], NOT_READY)
    try:
        write_request(base, session_id, parent_id, now, nonce=payload["nonce"])
    except OSError:
        return _failure(payload["nonce"], INTERNAL)
    response = wait_response(base, payload["nonce"], timeout=timeout, cancelled=cancelled)
    if response["ok"] and response["sessionId"] != session_id:
        return _failure(payload["nonce"], CURRENT_MISMATCH)
    return response
