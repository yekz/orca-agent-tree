"""Read-only TRAE CLI 2.0 (traecli / traex) rollout history.

TRAE CLI is a Codex-family CLI: rollouts live under
${TRAECLI_HOME:-${TRAE_HOME:-~/.trae}/cli}/sessions as JSONL, with TRAE's own
history_mutation records for prompts and tool calls. The IDE store is encrypted
and is not read. Native rollouts are scanned incrementally in memory.
"""
import json
import math
import os
import re
from pathlib import Path

from activity import activity_rows, finish_activity, settle_activity, tool_command

LIMIT = 100
DETAIL = 10
MESSAGES = 6
CALLS = {'function_call', 'custom_tool_call', 'web_search_call', 'local_shell_call'}
OUTPUTS = {'function_call_output', 'custom_tool_call_output'}
EVENTS = {'task_started': 'running', 'task_complete': 'completed',
          'turn_complete': 'completed', 'turn_aborted': 'interrupted',
          'turn_failed': 'failed', 'task_failed': 'failed'}
TERMINAL = {'task_complete', 'turn_complete', 'turn_aborted', 'turn_failed', 'task_failed'}
INJECTIONS = ('<system-reminder>', '<environment_context>', '<permissions',
              '<user_instructions>', '<turn_aborted>', '<collaboration_mode>',
              '<skill', '# AGENTS.md', 'You are working inside Orca')
_CACHE = {}


def _cli_home():
    home = os.getenv('TRAECLI_HOME')
    if home:
        return Path(home).expanduser()
    base = os.getenv('TRAE_HOME')
    return (Path(base).expanduser() if base else Path.home() / '.trae') / 'cli'


def _stamp(value):
    if isinstance(value, bool):
        return 0
    if isinstance(value, (int, float)):
        number = int(value)
        if number <= 0:
            return 0
        if number < 10**11:
            return number * 1000
        if number < 10**14:
            return number
        if number < 10**17:
            return number // 1000
        return number // 1000000
    if not isinstance(value, str) or not value.strip():
        return 0
    try:
        text = value.strip()
        if text.endswith(('Z', 'z')):
            text = text[:-1] + '+00:00'
        from datetime import datetime, timezone
        parsed = datetime.fromisoformat(text)
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        return int(parsed.timestamp() * 1000)
    except (ValueError, OverflowError, OSError):
        return 0


def _number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return 0
    return int(value) if math.isfinite(value) and value > 0 else 0


def _segment(path):
    parts = [part for part in re.split(r'[\\/]+', str(path or '').strip()) if part]
    return parts[-1] if parts else ''


def _safe_name(value):
    name = re.sub(r'[^A-Za-z0-9_.:-]', '', str(value or ''))[:60]
    return name or 'tool'


def _text(value):
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        parts = []
        for block in value:
            if isinstance(block, str):
                parts.append(block)
            elif isinstance(block, dict) and block.get('type') in ('text', 'output_text', 'Text', 'input_text'):
                text = block.get('text')
                if isinstance(text, str):
                    parts.append(text)
        return '\n'.join(parts)
    return ''


def _prompt_ok(text, item=None):
    value = text.strip()
    if not value:
        return False
    low = value[:100].lower()
    if any(value.startswith(prefix) or low.startswith(prefix.lower()) for prefix in INJECTIONS):
        return False
    meta = item.get('internal_chat_message_metadata_passthrough') if isinstance(item, dict) else None
    if isinstance(meta, dict):
        kinds = meta.get('content_item_kinds')
        if isinstance(kinds, list) and kinds and 'user.text' not in kinds:
            return False
    return True


def _state(ino=None, mtime=0):
    return dict(ino=ino, size=-1, pos=0, mtime=mtime,
                sid='', cwd='', title='', model='', effort='',
                status='unknown', first=0, last=0, turn_start=0,
                turn_count=0, user_count=0, preview='', messages=[],
                recent_users=[], logs=[], calls={}, call_count=0,
                context=None, window=0, activity=[])


def _record_user(state, text, stamp, turn=None):
    text = text.strip()
    if not text:
        return
    for old_text, old_turn, old_stamp in state['recent_users']:
        if old_text == text and ((turn and old_turn and turn == old_turn)
                                 or abs((stamp or 0) - (old_stamp or 0)) <= 5000):
            return
    state['recent_users'].append((text, turn, stamp))
    del state['recent_users'][:-8]
    state['user_count'] += 1
    if not state['title']:
        state['title'] = ' '.join(text.split())[:90]
    state['messages'].append(('user', text[:800]))
    del state['messages'][:-24]


def _record_assistant(state, text, stamp):
    text = text.strip()
    if not text or text.startswith('gAAAA'):
        return
    state['preview'] = text[:4096]
    message = text[:800]
    messages = state['messages']
    if messages and messages[-1][0] == 'assistant':
        previous = messages[-1][1]
        if previous == message:
            return
        if message.startswith(previous):
            messages[-1] = ('assistant', message)
            return
        if previous.startswith(message):
            return
    messages.append(('assistant', message))
    del messages[:-24]


def _record_call(state, item, stamp):
    key = item.get('call_id') or item.get('id')
    if key and key in state['calls']:
        return
    log = dict(time=stamp or state['last'], name=_safe_name(item.get('name') or item.get('type')),
               command=tool_command(item), state='running')
    if not key:
        key = f'auto-{state["call_count"]}'
    state['calls'][key] = log
    state['logs'].insert(0, log)
    del state['logs'][40:]
    state['activity'].append([stamp or state['last'], 'tool', 'running', key])
    if len(state['activity']) > 240:
        del state['activity'][:120]
    state['call_count'] += 1


def _record_output(state, item):
    log = state['calls'].get(item.get('call_id'))
    if log:
        outcome = 'failed' if item.get('is_error') else 'completed'
        log['state'] = outcome
        finish_activity(state, item.get('call_id'), outcome)
        return
    for entry in reversed(state['activity']):
        if len(entry) > 3 and entry[3] == item.get('call_id'):
            entry[2] = 'failed' if item.get('is_error') else 'completed'
            break


def _history_mutation(state, payload, stamp):
    if not isinstance(payload, dict) or payload.get('operation') != 'append':
        return
    turn = payload.get('turn_id')
    completions = payload.get('display_completions')
    if isinstance(completions, list):
        for completion in completions:
            if not isinstance(completion, dict):
                continue
            item = completion.get('item')
            if not isinstance(item, dict):
                continue
            text = _text(item.get('content')) or (item.get('text') if isinstance(item.get('text'), str) else '')
            at = _stamp(completion.get('completed_at_ms') or completion.get('started_at_ms')) or stamp
            if item.get('type') == 'UserMessage':
                if _prompt_ok(text, item):
                    _record_user(state, text, at, completion.get('turn_id') or turn)
            elif item.get('type') == 'AgentMessage' and text.strip():
                _record_assistant(state, text, at)
    items = payload.get('items')
    if not isinstance(items, list):
        return
    for item in items:
        if not isinstance(item, dict):
            continue
        kind = item.get('type')
        if kind in CALLS:
            _record_call(state, item, stamp)
        elif kind in OUTPUTS:
            _record_output(state, item)
        elif kind == 'reasoning':
            state['activity'].append([stamp or state['last'], 'thinking', 'completed'])
            if len(state['activity']) > 480:
                del state['activity'][:240]
        elif kind == 'message':
            text = _text(item.get('content'))
            if item.get('role') == 'assistant':
                if text.strip():
                    _record_assistant(state, text, stamp)
            elif item.get('role') == 'user' and _prompt_ok(text, item):
                _record_user(state, text, stamp, turn)


def _response_item(state, payload, stamp):
    if not isinstance(payload, dict):
        return
    kind = payload.get('type')
    if kind in CALLS:
        _record_call(state, payload, stamp)
    elif kind in OUTPUTS:
        _record_output(state, payload)
    elif kind == 'reasoning':
        state['activity'].append([stamp or state['last'], 'thinking', 'completed'])
        if len(state['activity']) > 480:
            del state['activity'][:240]
    elif kind == 'message' and payload.get('role') == 'assistant':
        text = _text(payload.get('content'))
        if text.strip():
            _record_assistant(state, text, stamp)


def _event_msg(state, payload, stamp):
    if not isinstance(payload, dict):
        return
    kind = payload.get('type')
    if kind == 'task_started':
        state['status'] = 'running'
        state['turn_start'] = stamp or state['last']
        state['turn_count'] += 1
        state['preview'] = ''
        window = _number(payload.get('model_context_window'))
        if window:
            state['window'] = window
    elif kind in EVENTS:
        state['status'] = EVENTS[kind]
        if kind in TERMINAL:
            for log in state['logs']:
                if log['state'] == 'running':
                    log['state'] = 'unknown'
            settle_activity(state, 'interrupted' if kind == 'turn_aborted' else 'unknown')
        if kind in ('task_complete', 'turn_complete'):
            text = payload.get('last_agent_message')
            if isinstance(text, str) and text.strip():
                _record_assistant(state, text, stamp)
    elif kind == 'token_count':
        info = payload.get('info') if isinstance(payload.get('info'), dict) else {}
        window = _number(info.get('model_context_window') or payload.get('model_context_window') or state['window'])
        usage = info.get('last_token_usage') if isinstance(info.get('last_token_usage'), dict) else {}
        used = _number(usage.get('total_tokens'))
        if window:
            state['window'] = window
            if used:
                state['context'] = dict(usedTokens=used, windowTokens=window)
    elif kind == 'user_message':
        text = payload.get('message')
        if isinstance(text, str) and text.strip():
            _record_user(state, text, stamp, payload.get('turn_id'))
    elif kind == 'item_completed':
        item = payload.get('item') if isinstance(payload.get('item'), dict) else {}
        text = _text(item.get('content')) or (item.get('text') if isinstance(item.get('text'), str) else '')
        if item.get('type') == 'UserMessage':
            if _prompt_ok(text, item):
                _record_user(state, text, stamp, payload.get('turn_id'))
        elif item.get('type') == 'AgentMessage' and text.strip():
            _record_assistant(state, text, stamp)
    elif kind == 'agent_message':
        text = payload.get('message')
        if isinstance(text, str) and text.strip():
            _record_assistant(state, text, stamp)


def _consume(state, record):
    if not isinstance(record, dict):
        return
    kind = record.get('type')
    payload = record.get('payload') if isinstance(record.get('payload'), dict) else {}
    stamp = _stamp(record.get('timestamp'))
    if stamp:
        if not state['first'] or stamp < state['first']:
            state['first'] = stamp
        if stamp > state['last']:
            state['last'] = stamp
    if kind == 'session_meta':
        sid = payload.get('id') or payload.get('session_id')
        if isinstance(sid, str) and sid.strip() and not state['sid']:
            state['sid'] = sid.strip()
        cwd = payload.get('cwd')
        if isinstance(cwd, str) and cwd.strip():
            state['cwd'] = cwd.strip()
        profile = payload.get('model_execution_profile') if isinstance(payload.get('model_execution_profile'), dict) else {}
        model = profile.get('model')
        if isinstance(model, str) and model.strip() and not state['model']:
            state['model'] = model.strip()
    elif kind == 'turn_context':
        model = payload.get('model') or payload.get('model_slug') or payload.get('model_name')
        if isinstance(model, str) and model.strip():
            state['model'] = model.strip()
        effort = payload.get('effort') or payload.get('reasoning_effort') or payload.get('model_reasoning_effort')
        if isinstance(effort, str) and effort.strip():
            state['effort'] = effort.strip()
        cwd = payload.get('cwd')
        if isinstance(cwd, str) and cwd.strip() and not state['cwd']:
            state['cwd'] = cwd.strip()
    elif kind == 'event_msg':
        _event_msg(state, payload, stamp)
    elif kind == 'response_item':
        _response_item(state, payload, stamp)
    elif kind == 'history_mutation':
        _history_mutation(state, payload, stamp)


def _scan(file, state):
    st = file.stat()
    if state['ino'] != st.st_ino or state['size'] > st.st_size:
        state = _state(st.st_ino, st.st_mtime_ns)
    if state['pos'] < st.st_size:
        with file.open('rb') as stream:
            stream.seek(state['pos'])
            while True:
                line = stream.readline()
                if not line or not line.endswith(b'\n'):
                    break
                state['pos'] = stream.tell()
                try:
                    record = json.loads(line.decode('utf8', 'replace'))
                except (ValueError, UnicodeError):
                    continue
                _consume(state, record)
    state.update(ino=st.st_ino, size=st.st_size, mtime=st.st_mtime_ns)
    return state


def _file_id(file):
    match = re.search(r'([0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12})$', file.stem)
    return match.group(1) if match else file.stem


def collect():
    home = _cli_home()
    sessions = home / 'sessions'
    if not sessions.is_dir():
        _CACHE.clear()
        return []
    files = []
    try:
        for file in sessions.rglob('rollout-*.jsonl'):
            if file.is_file():
                try:
                    files.append((file.stat().st_mtime_ns, file))
                except OSError:
                    pass
    except OSError:
        return []
    files.sort(key=lambda item: item[0], reverse=True)
    selected = set()
    rows = []
    for index, (mtime_ns, file) in enumerate(files[:LIMIT]):
        key = str(file)
        selected.add(key)
        try:
            state = _scan(file, _CACHE.get(key) or _state())
        except OSError:
            continue
        _CACHE[key] = state
        sid = state['sid'] or _file_id(file)
        if not re.fullmatch(r'[A-Za-z0-9_.-]{1,200}', sid):
            continue
        fallback = mtime_ns // 1000000
        start = state['first'] or fallback
        last = max(state['last'], start) or fallback
        workspace = state['cwd']
        project = _segment(workspace) or '@workspace'
        row = dict(id='trae:' + sid, source='Trae', parent=None,
                   title=state['title'] or project, project=project,
                   workspace=workspace, start=start, last=last,
                   status=state['status'], model=state['model'],
                   detail='', logs=[dict(log) for log in state['logs']] if index < DETAIL else [],
                   count=state['call_count'],
                   turnCount=state['turn_count'] or state['user_count'])
        if state['effort']:
            row['effort'] = state['effort']
        if state['context']:
            row['context'] = dict(state['context'])
        if state['preview']:
            row['preview'] = state['preview']
        if state['status'] == 'running' and state['turn_start']:
            row['turnStart'] = state['turn_start']
        if index < DETAIL and state['messages']:
            row['messages'] = state['messages'][-MESSAGES:]
        if index < DETAIL:
            samples = activity_rows([dict(activity=state['activity'])])
            if samples:
                row['activity'] = samples
        rows.append(row)
    for key in list(_CACHE):
        if key not in selected:
            _CACHE.pop(key, None)
    return sorted(rows, key=lambda row: row['last'], reverse=True)
