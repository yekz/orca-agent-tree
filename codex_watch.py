"""Read only native Codex thread relations and tool metadata. Includes short assistant previews."""
import datetime
from activity import activity_rows, finish_activity, settle_activity, tool_command
import json
import os
import sqlite3
import threading
import time
from contextlib import closing
from pathlib import Path

_HOME = Path(os.getenv("CODEX_HOME") or Path.home()/".codex").resolve()
_CACHE = {}
_LOCK = threading.Lock()
_EVENTS = {"task_started":"running", "task_complete":"completed", "turn_aborted":"interrupted",
           "turn_failed":"failed", "task_failed":"failed"}
_CALLS = {"function_call","custom_tool_call","web_search_call","local_shell_call"}


def _scan(file, child):
    """Skip forked history by the provider's ordinal. Resume at last full line."""
    st = file.stat()
    cache = _CACHE.get(file)
    if (not cache or cache["ino"] != st.st_ino or cache["size"] > st.st_size
            or (cache["size"] == st.st_size and cache["mtime"] != st.st_mtime_ns)):
        cache = dict(ino=st.st_ino, size=-1, pos=0, skip=0, status="unknown",
                     last=0, turn=None, count=0, logs=[], activity=[])
        _CACHE[file] = cache
    if cache["size"] == st.st_size:
        return cache
    with file.open("rb", buffering=1024*256) as stream:
        stream.seek(cache["pos"])
        while cache["pos"] < st.st_size:
            line = stream.readline()
            if not line.endswith(b"\n"):
                break
            first = cache["pos"] == 0
            cache["pos"] += len(line)
            if cache["skip"]:
                cache["skip"] -= 1
                continue
            if not first and not any(k in line[:150] for k in (b'event_msg', b'response_item')):
                continue
            # Only parse lifecycle events and tool metadata, never emit tool inputs.
            if not first and not any(k in line[:240] for k in (b'task_', b'turn_aborted', b'turn_failed', b'call', b'assistant', b'token_count', b'"reasoning"')):
                continue
            try:
                # Large outputs can contain binary attachments. Only the header is used.
                if b'"function_call"' not in line[:240] and len(line) > 2048 and b'"call_id":' in line[:512]:
                    for marker in (b',"output":', b',"input":', b',"arguments":'):
                        ix = line.find(marker, 0, 768)
                        if ix >= 0 and b'"call_id":' in line[:ix]:
                            line = line[:ix] + b'}}'
                            break
                record = json.loads(line)
                payload = record["payload"]
                if first and child and record["type"] == "session_meta":
                    cache["skip"] = int(payload.get("subagent_history_start_ordinal") or 0)
                    continue
                t = int(datetime.datetime.fromisoformat(record["timestamp"].replace("Z","+00:00")).timestamp()*1000)
                kind = payload.get("type")
                if record["type"] == "event_msg" and kind in _EVENTS:
                    cache["status"] = _EVENTS[kind]
                    if kind == "task_started":
                        cache["turnStart"] = t
                        cache["turns"] = cache.get("turns", 0) + 1
                        cache["preview"] = ""
                        cache["turn"] = payload.get("root_turn_id")
                    else:
                        for log in cache["logs"]:
                            if log["state"] == "running":
                                log["state"] = "unknown"
                        settle_activity(cache, "interrupted" if kind == "turn_aborted" else "unknown")
                elif kind=='token_count':
                    info=payload.get('info') or {}
                    if info.get('model_context_window'):
                        cache['context']=dict(usedTokens=(info.get('last_token_usage') or {}).get('total_tokens'),windowTokens=info['model_context_window'])
                    continue
                elif kind=='message' and payload.get("role")=="assistant" and payload.get("phase") in ("commentary","final_answer",None):
                    text=" ".join(x.get("text","") for x in payload.get("content",[]) if x.get("type")=="output_text").strip()
                    if text and not text.startswith("gAAAA"):cache["preview"]=text[:800]
                elif record["type"] == "response_item" and kind in _CALLS:
                    cache["count"] += 1
                    state = "running" if payload.get("call_id") else payload.get("status") or "unknown"
                    cache["logs"].insert(0,dict(time=t, command=tool_command(payload), name=str(payload.get("name") or kind)[:80],
                                                state=state, ref=payload.get("call_id")))
                    del cache["logs"][30:]
                    ref = payload.get("call_id")
                    cache["activity"].append([t, "tool", state, ref])
                    if len(cache["activity"]) > 480:
                        del cache["activity"][:240]
                elif kind == "reasoning" and record["type"] == "response_item":
                    cache["activity"].append([t, "thinking", "completed"])
                    if len(cache["activity"]) > 480:
                        del cache["activity"][:240]
                elif kind in ("function_call_output","custom_tool_call_output") and payload.get("call_id"):
                    for log in cache["logs"]:
                        if log["ref"] == payload["call_id"]:
                            outcome = "failed" if _failed_output(payload) else "completed"
                            log["state"] = outcome
                            finish_activity(cache, payload["call_id"], outcome)
                            break
                cache["last"] = max(cache["last"], t)
            except (ValueError, TypeError, AttributeError, KeyError):
                continue
    cache.update(size=st.st_size, mtime=st.st_mtime_ns)
    return cache


def _failed_output(payload):
    """Recognize explicit failure headers without storing any tool output."""
    if payload.get("is_error") or payload.get("status") in ("failed", "error"):
        return True
    output = payload.get("output")
    if isinstance(output, list):
        head = " ".join(str(block.get("text", "")) for block in output[:3] if isinstance(block, dict))[:600]
    elif isinstance(output, str):
        head = output[:600]
    else:
        head = ""
    if "Script failed" in head:
        return True
    compact = head.replace(" ", "")
    if '"exit_code":' in compact:
        return '"exit_code":0' not in compact
    return False


def _is_auto_review(row):
    """Exclude Codex's internal Guardian auto-review threads from session lists."""
    keys = row.keys()
    if row["model"] == "codex-auto-review":
        return True
    if "thread_source" in keys and row["thread_source"] == "guardian_review":
        return True
    if "source" in keys and isinstance(row["source"], str) and row["source"].startswith("{"):
        try:
            sub = (json.loads(row["source"]) or {}).get("subagent")
            if isinstance(sub, dict) and sub.get("other") == "guardian":
                return True
        except ValueError:
            pass
    return False


def collect():
    if not (_HOME/"state_5.sqlite").is_file():return []
    with _LOCK, closing(sqlite3.connect((_HOME/"state_5.sqlite").as_uri()+"?mode=ro",uri=True,timeout=.5)) as db:
        db.row_factory = sqlite3.Row
        cols = {r[1] for r in db.execute("PRAGMA table_info(threads)").fetchall()}
        extra = "".join(f",t.{c}" for c in ("source", "thread_source") if c in cols)
        rows = db.execute(f"""
            SELECT t.id,t.agent_path,t.agent_nickname,t.model,t.rollout_path,t.created_at_ms,
                   t.updated_at_ms,t.name,t.title,t.originator,t.cwd,e.parent_thread_id{extra}
            FROM threads t LEFT JOIN thread_spawn_edges e ON e.child_thread_id=t.id
            WHERE e.child_thread_id IS NOT NULL OR t.archived=0 OR t.id IN (SELECT parent_thread_id FROM thread_spawn_edges)
            ORDER BY t.created_at_ms DESC""").fetchall()
        rows = [r for r in rows if not _is_auto_review(r)]
        ids = {r["id"] for r in rows}
        result = []
        now = int(time.time()*1000)
        for r in rows:
            p = r["parent_thread_id"]
            start = r["created_at_ms"] or 0
            file = Path(r["rollout_path"].removeprefix("\\\\?\\")).resolve()
            c = {}
            if file.is_relative_to(_HOME) and file.suffix == ".jsonl":
                try:
                    c = _scan(file, bool(p))
                except OSError:
                    pass
            last = c.get("last") or r["updated_at_ms"] or start
            status = c.get("status", "unknown")
            if status == "running" and now-last > 180000:
                status = "idle"
            title = (r["agent_path"] or r["agent_nickname"] or "@agent").split("/")[-1] if p else "Codex · "+Path(r["cwd"]).name
            detail = ("@agent · "+(r["agent_nickname"] or title)+"") if p else "Codex"
            if not c:
                detail += " · @readError"
            result.append(dict(id="codex:"+r["id"], parent="codex:"+p if p in ids else None,
                project=Path(r["cwd"]).name,workspace=r["cwd"],origin=r["originator"],title=title if p else (r["name"] or r["title"] or title),source="Codex",model=r["model"] or "",status=status,start=start,last=last,
                detail=detail,logs=[dict(time=x["time"],name=x["name"],command=x.get("command",""),state=x["state"]) for x in c.get("logs",[])],
                activity=activity_rows([dict(activity=c.get("activity",[]))]),
                turnStart=c.get("turnStart"),turnCount=c.get("turns"),preview=c.get("preview",""),context=c.get("context"),count=c.get("count",0),root_turn_id=c.get("turn")))
        return result
