"""Read-only Qoder CLI and Qoder CN CLI project history.

Each session is an append-only JSONL transcript under
~/.qoder/projects or ~/.qoder-cn/projects. Only recent summaries and a short
message/tool tail are exposed. IDE databases are encrypted and are not read.
"""
import json
import os
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from activity import activity_rows, command_text, finish_activity

LIMIT = 100
DETAIL = 10
MESSAGES = 6
COMPLETE = {'end_turn', 'stop_sequence', 'stop', 'length'}
TYPES = {'workspace-directories', 'runtime-config', 'user', 'assistant',
         'custom-title', 'ai-title', 'last-prompt', 'active-leaf'}
_CACHE = {}
_META = {}
_LABELS = {}
DEFAULT_LABELS = {
    'lmodel': 'QoDuck', 'hmodel': 'HungerG', 'smodel': 'Sonus',
    'xmodel': 'MiMo-V2.6-Pro', 'qmodel_38o': 'Qwen3.8-Omni-Flash',
}


def _roots():
    home = Path.home()

    def config(env, default):
        value = os.getenv(env)
        return Path(value).expanduser() if value else home / default

    return ((config('QODER_CONFIG_DIR', '.qoder'), 'Qoder', 'qoder:', 'com.qoder.app.stable'),
            (config('QODERCN_CONFIG_DIR', '.qoder-cn'), 'Qoder CN', 'qoder-cn:', 'com.qodercn.app.stable'))


def _real_home():
    try:
        return Path.home().resolve() == Path(os.path.expanduser('~')).resolve()
    except OSError:
        return False


def _app_meta(app_folder):
    """Desktop app session titles/models, read only when the real user profile is inspected."""
    if os.name != 'nt' or not _real_home():
        return {}
    appdata = os.getenv('APPDATA')
    if not appdata:
        return {}
    path = Path(appdata) / app_folder / 'main.sqlite'
    try:
        stamp = path.stat().st_mtime_ns
    except OSError:
        return {}
    cached = _META.get(app_folder)
    if cached and cached[0] == stamp:
        return cached[1]
    meta = {}
    for query in ('?mode=ro', '?mode=ro&immutable=1'):
        try:
            with sqlite3.connect(path.as_uri() + query, uri=True, timeout=0.3) as db:
                for sid, title, model, cwd in db.execute(
                        'select session_id, title, model, cwd from chat_sessions'):
                    if isinstance(sid, str) and sid:
                        meta[sid] = dict(
                            title=title if isinstance(title, str) else '',
                            model=model if isinstance(model, str) else '',
                            cwd=cwd if isinstance(cwd, str) else '')
            break
        except (sqlite3.Error, OSError, ValueError):
            continue
    _META[app_folder] = (stamp, meta)
    return meta


def _model_labels(config):
    """Map internal model keys (dfmodel, lmodel...) to the names Qoder shows in its picker."""
    path = config / '.auth' / 'dynamic-texts.json'
    try:
        stamp = path.stat().st_mtime_ns
    except OSError:
        return dict(DEFAULT_LABELS)
    cached = _LABELS.get(str(path))
    if cached and cached[0] == stamp:
        return dict(cached[1])
    labels = dict(DEFAULT_LABELS)
    try:
        data = json.loads(path.read_text(encoding='utf8'))
        tables = data.get('locales') if isinstance(data, dict) else None
        found = {}
        for code in ('en', 'zh-CN'):
            table = tables.get(code) if isinstance(tables, dict) else None
            if not isinstance(table, dict):
                continue
            for key, value in table.items():
                if (isinstance(key, str) and isinstance(value, str)
                        and key.startswith('modelSelector.item.') and key.count('.') == 2):
                    name = key.split('.')[-1]
                    text = value.strip()
                    if name not in found and text:
                        found[name] = text
        labels.update(found)
    except (OSError, ValueError, TypeError):
        pass
    _LABELS[str(path)] = (stamp, labels)
    return labels


def _title_text(text):
    value = str(text or '')
    value = re.sub(r'(?m)^\s*-\s*文件：.*$', ' ', value)
    value = re.sub(r'(?m)^\s*附件引用：.*$', ' ', value)
    return ' '.join(value.split())[:90]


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
        parsed = datetime.fromisoformat(text)
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        return int(parsed.timestamp() * 1000)
    except (ValueError, OverflowError, OSError):
        return 0


def _segment(path):
    parts = [part for part in re.split(r'[\\/]+', str(path or '').strip()) if part]
    return parts[-1] if parts else ''


def _scratch(path):
    """Qoder's default workspace is Documents/Qoder/<date>/<short-id>."""
    parts = [part for part in re.split(r'[\\/]+', str(path or '').strip()) if part]
    return len(parts) >= 3 and parts[-3] == 'Qoder' and parts[-2].count('-') == 2


def _brief(text, limit=90):
    value = ' '.join(str(text or '').split())
    return value[:limit]


def _safe_name(value):
    name = re.sub(r'[^A-Za-z0-9_.:-]', '', str(value or ''))[:60]
    return name or 'tool'


def _state(ino=None, mtime=0):
    return dict(ino=ino, size=-1, pos=0, mtime=mtime,
                sid='', cwd='', custom_title='', last_prompt='',
                model_cfg='', model_assistant='', effort='',
                first=0, last=0,
                users={}, assistants={}, conv=[],
                tools={}, tool_count=0, automated=False, human_checked=False,
                activity=[])


def _tool_use(state, block, stamp):
    key = block.get('id') or block.get('tool_use_id')
    if not isinstance(key, str) or not key:
        key = f'tool-{state["tool_count"]}'
    if key in state['tools']:
        return
    tool_input = block.get('input')
    command = command_text(tool_input) if isinstance(tool_input, dict) else ''
    state['tools'][key] = dict(time=stamp or state['last'],
                               name=_safe_name(block.get('name')),
                               command=command, state='unknown')
    state['activity'].append([stamp or state['last'], 'tool', 'unknown', key])
    if len(state['activity']) > 480:
        del state['activity'][:240]
    state['tool_count'] += 1


def _tool_results(state, record):
    message = record.get('message') if isinstance(record.get('message'), dict) else {}
    content = message.get('content')
    if not isinstance(content, list):
        return
    for block in content:
        if not isinstance(block, dict) or block.get('type') != 'tool_result':
            continue
        log = state['tools'].get(block.get('tool_use_id'))
        if log:
            log['state'] = 'failed' if block.get('is_error') else 'completed'
            finish_activity(state, block.get('tool_use_id'), log['state'])


def _user(state, record, stamp):
    message = record.get('message') if isinstance(record.get('message'), dict) else {}
    content = message.get('content')
    texts = []
    if isinstance(content, str):
        texts.append(content)
    elif isinstance(content, list):
        for block in content:
            if isinstance(block, dict) and block.get('type') == 'text':
                text = block.get('text')
                if isinstance(text, str) and text.strip():
                    texts.append(text)
    text = '\n'.join(texts).strip()
    if not text or record.get('isMeta') is True:
        return
    origin = record.get('origin')
    if isinstance(origin, dict) and origin.get('kind') not in (None, 'human'):
        return
    if not state['human_checked']:
        state['human_checked'] = True
        request_set = record.get('requestSetId')
        if isinstance(request_set, str) and re.match(r'^(wiki|knowledge-card):', request_set):
            state['automated'] = True
        elif text.startswith('The following is the core objective of the document'):
            state['automated'] = True
    key = record.get('uuid')
    key = str(key) if isinstance(key, str) and key else f'user-{len(state["users"])}'
    if key in state['users']:
        return
    state['users'][key] = dict(text=text, time=stamp)
    state['conv'].append(('user', key))


def _assistant(state, record, stamp):
    message = record.get('message') if isinstance(record.get('message'), dict) else {}
    key = message.get('id') or record.get('uuid')
    key = str(key) if isinstance(key, (str, int)) and str(key) else f'assistant-{len(state["assistants"])}'
    group = state['assistants'].get(key)
    if not group:
        group = dict(texts=[], stop='', model='', time=stamp, thinking=False)
        state['assistants'][key] = group
        state['conv'].append(('assistant', key))
    if stamp and (not group['time'] or stamp > group['time']):
        group['time'] = stamp
    model = message.get('model')
    if isinstance(model, str) and model and model != '<synthetic>':
        group['model'] = model
        state['model_assistant'] = model
    stop = message.get('stop_reason')
    if isinstance(stop, str) and stop:
        group['stop'] = stop
    content = message.get('content')
    if not isinstance(content, list):
        return
    for block in content:
        if not isinstance(block, dict):
            continue
        kind = block.get('type')
        if kind == 'text':
            text = block.get('text')
            if isinstance(text, str) and text.strip() and text not in group['texts']:
                group['texts'].append(text)
        elif kind == 'tool_use':
            _tool_use(state, block, stamp)
        elif kind == 'thinking' and not group['thinking'] and isinstance(block.get('thinking'), str) and block['thinking'].strip():
            group['thinking'] = True
            state['activity'].append([group['time'] or state['last'], 'thinking', 'completed'])
            if len(state['activity']) > 480:
                del state['activity'][:240]


def _consume(state, record):
    if not isinstance(record, dict):
        return
    kind = record.get('type')
    stamp = _stamp(record.get('timestamp'))
    if stamp:
        if not state['first'] or stamp < state['first']:
            state['first'] = stamp
        if stamp > state['last']:
            state['last'] = stamp
    sid = record.get('sessionId')
    if isinstance(sid, str) and sid.strip() and not state['sid']:
        state['sid'] = sid.strip()
    if kind == 'workspace-directories':
        dirs = record.get('directories')
        if isinstance(dirs, list):
            for directory in dirs:
                if isinstance(directory, str) and directory.strip():
                    state['cwd'] = directory.strip()
                    break
    elif kind == 'runtime-config':
        model = record.get('model')
        if isinstance(model, str) and model.strip():
            state['model_cfg'] = model.strip()
        effort = record.get('reasoningEffort')
        if isinstance(effort, str) and effort.strip():
            state['effort'] = effort.strip()
    elif kind == 'user':
        _tool_results(state, record)
        _user(state, record, stamp)
    elif kind == 'assistant':
        _assistant(state, record, stamp)
    elif kind in ('custom-title', 'ai-title'):
        value = record.get('customTitle' if kind == 'custom-title' else 'aiTitle')
        if isinstance(value, str) and value.strip():
            state['custom_title'] = value.strip()
    elif kind == 'last-prompt':
        value = record.get('lastPrompt')
        if isinstance(value, str) and value.strip():
            state['last_prompt'] = value.strip()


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
                head = line[:240]
                match = re.search(rb'"type"\s*:\s*"([^"]+)"', head)
                if match and match.group(1).decode('ascii', 'ignore') not in TYPES:
                    continue
                try:
                    record = json.loads(line.decode('utf8', 'replace'))
                except (ValueError, UnicodeError):
                    continue
                _consume(state, record)
    state.update(ino=st.st_ino, size=st.st_size, mtime=st.st_mtime_ns)
    return state


def _files(root):
    result = []
    stack = [str(root)]
    while stack:
        folder = stack.pop()
        try:
            with os.scandir(folder) as entries:
                for entry in entries:
                    try:
                        if entry.is_dir(follow_symlinks=False):
                            if entry.name != 'subagents':
                                stack.append(entry.path)
                        elif (entry.name.endswith('.jsonl')
                              and not entry.name.startswith('agent-')
                              and entry.is_file(follow_symlinks=False)):
                            result.append((entry.stat().st_mtime_ns, Path(entry.path)))
                    except OSError:
                        pass
        except OSError:
            pass
    return result


def _messages(state):
    messages = []
    for role, key in state['conv']:
        if role == 'user':
            text = state['users'].get(key, {}).get('text', '')
        else:
            group = state['assistants'].get(key) or {}
            text = '\n'.join(group.get('texts', [])).strip()
        if text:
            messages.append((role, text[:800]))
    return messages[-MESSAGES:]


def _first_prompt(state):
    for role, key in state['conv']:
        if role == 'user':
            text = state['users'].get(key, {}).get('text', '')
            if text.strip():
                return text
    return ''


def _status(state):
    if state['conv'] and state['conv'][-1][0] == 'assistant':
        group = state['assistants'].get(state['conv'][-1][1]) or {}
        if group.get('stop') in COMPLETE:
            return 'completed'
    return 'unknown'


def collect():
    selected = set()
    rows = []
    for config, source, prefix, app_folder in _roots():
        root = config / 'projects'
        labels = _model_labels(config)
        app_meta = _app_meta(app_folder)
        files = _files(root) if root.is_dir() else []
        files.sort(key=lambda item: item[0], reverse=True)
        index = 0
        for mtime_ns, file in files:
            if index >= LIMIT:
                break
            key = str(file)
            selected.add(key)
            try:
                state = _scan(file, _CACHE.get(key) or _state())
            except OSError:
                continue
            _CACHE[key] = state
            if state['automated']:
                continue
            if not state['first'] and not state['conv']:
                continue
            sid = state['sid'] or file.stem
            if not re.fullmatch(r'[A-Za-z0-9_.-]{1,200}', sid):
                continue
            native = app_meta.get(sid, {})
            fallback = mtime_ns // 1000000
            start = state['first'] or fallback
            last = max(state['last'], start) or fallback
            workspace = state['cwd'] or native.get('cwd', '')
            if _scratch(workspace):
                workspace = ''
            project = _segment(workspace) or '@workspace'
            title = (state['custom_title'] or native.get('title', '').strip()
                     or _title_text(_first_prompt(state) or state['last_prompt']) or project)
            raw_model = state['model_assistant'] or state['model_cfg'] or native.get('model', '')
            if isinstance(raw_model, str) and '/' in raw_model:
                raw_model = raw_model.split('/')[-1] or raw_model
            label = labels.get(raw_model, '') if isinstance(raw_model, str) else ''
            model = label or raw_model
            logs = []
            if index < DETAIL:
                logs = sorted((dict(log) for log in state['tools'].values()),
                              key=lambda log: log['time'], reverse=True)[:24]
            row = dict(id=prefix + sid, source=source, parent=None,
                       title=title, project=project, workspace=workspace,
                       start=start, last=last, status=_status(state),
                       model=model,
                       detail='', logs=logs,
                       count=state['tool_count'], turnCount=len(state['users']))
            if state['effort']:
                row['effort'] = state['effort']
            if index < DETAIL:
                messages = _messages(state)
                if messages:
                    row['messages'] = messages
                samples = activity_rows([dict(activity=state['activity'])])
                if samples:
                    row['activity'] = samples
            rows.append(row)
            index += 1
    for key in list(_CACHE):
        if key not in selected:
            _CACHE.pop(key, None)
    return sorted(rows, key=lambda row: row['last'], reverse=True)
