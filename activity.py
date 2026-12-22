"""Short display-only shell excerpts. Do not return raw command payloads."""
import json
import re

SENSITIVE = re.compile(
    r"(?i)(?:password|passwd|secret|bearer|authorization|cookie|credential|token|"
    r"api[_ -]?key|private[_ -]?key|access[_ -]?key|sk-|github_pat_|gh[pousr]_|"
    r"AKIA|AIza|密钥|密码|口令|令牌|https?://\S+[@?]|(?:^|\s)-(?:u|p|h)\s|"
    r"[A-Za-z0-9_+/=-]{40,}|-----BEGIN|(?:^|\s)[A-Z_]\w*=)"
)


def command_text(value):
    if isinstance(value, dict):
        value = value.get("command") or value.get("cmd")
    if isinstance(value, list):
        value = " ".join(x for x in value if isinstance(x, str))
    if not isinstance(value, str):
        return ""
    line = value.strip().splitlines()
    if not line:
        return ""
    first = " ".join(line[0].split())
    if SENSITIVE.search(first):
        exe = re.match(r"^[a-zA-Z][a-zA-Z0-9_.-]{0,18}(?=\s)", first)
        return (exe[0] + " " if exe else "") + "[…]"
    return first[:240] + (" …" if len(first)>240 or len(line)>1 else "")


def tool_command(payload):
    args = payload.get("arguments") or payload.get("action")
    if isinstance(args, str):
        try:
            args = json.loads(args)
        except ValueError:
            return ""
    return command_text(args) if isinstance(args, dict) else ""


READ_TOOLS = {'read', 'read_file', 'readfile', 'read_text_file'}
SEARCH_TOOLS = {'grep', 'glob', 'search', 'web_search', 'file_search', 'search_files'}


def command_excerpt(command):
    line = ' '.join(command.split())
    return line[:239].rstrip() + ' …' if len(line) > 240 else line


def operation_label(tool, args):
    # Expose only a known operation and a sanitized excerpt, never raw payloads or output.
    label = tool if re.fullmatch(r'[a-z0-9_.-]{1,42}', tool) and not SENSITIVE.search(tool) else 'tool'
    if not isinstance(args, dict):
        return label
    if tool in READ_TOOLS | {'write', 'edit', 'write_file', 'edit_file'}:
        path = args.get('path') or args.get('file_path') or args.get('filePath')
        if isinstance(path, str):
            leaf = re.split(r'[/\\]', path)[-1]
            if re.fullmatch(r'[\w.-]{1,65}', leaf) and not SENSITIVE.search(leaf) and not leaf.startswith('.'):
                return label + ' ' + leaf
    cmd = args.get('command') or args.get('cmd')
    if not isinstance(cmd, str) or SENSITIVE.search(cmd):
        return label
    excerpt = command_excerpt(cmd)
    if not excerpt or SENSITIVE.search(excerpt):
        return label
    return label + ' ' + excerpt


def record_thinking(turn, count):
    if not isinstance(count, int) or count <= 0:
        return
    stats = turn.setdefault('workerActivity', dict(tools=0, reads=0, searches=0, failed=0))
    stats['thinking'] = count


def record_worker_tool(turn, body):
    stats = turn.setdefault('workerActivity', dict(tools=0, reads=0, searches=0, failed=0))
    name = str(body.get('name') or 'tool').lower()
    bucket = 'reads' if name in READ_TOOLS else 'searches' if name in SEARCH_TOOLS else 'tools'
    stats[bucket] += 1
    if body.get('state') in ('failed', 'error'):
        stats['failed'] += 1
    # Journal rows arrive newest first.
    if 'latest' not in stats:
        stats['latest'] = operation_label(name, body.get('input'))


ACTIVITY_LIMIT = 240

def normalize_activity_state(state):
    value = str(state or '').lower()
    if value in ('failed', 'error'):
        return 'failed'
    if value in ('completed', 'done', 'succeeded', 'success'):
        return 'completed'
    if value == 'running':
        return 'running'
    return 'unknown'


def record_activity(node, at, kind, state='completed', ref=None, dedupe=False, limit=ACTIVITY_LIMIT):
    """Keep one bounded timestamp sample. Never stores commands, paths or reasoning text."""
    if not isinstance(at, (int, float)) or isinstance(at, bool) or at <= 0:
        return None
    stamp = int(at)
    entries = node.setdefault('activity', [])
    if dedupe and any(e[0] == stamp and e[1] == kind for e in entries[-32:]):
        return None
    entry = [stamp, 'thinking' if kind == 'thinking' else 'tool', normalize_activity_state(state)]
    if isinstance(ref, str) and ref:
        entry.append(ref)
    entries.append(entry)
    if len(entries) > limit * 2:
        entries.sort(key=lambda item: item[0])
        del entries[:len(entries) - limit]
    return entry


def finish_activity(node, ref, state):
    """Update the matching running sample when a tool result arrives."""
    if not isinstance(ref, str) or not ref:
        return
    for entry in reversed(node.get('activity') or []):
        if len(entry) > 3 and entry[3] == ref:
            entry[2] = normalize_activity_state(state)
            return


def settle_activity(node, state='unknown'):
    """Close samples that can no longer finish, such as calls at turn end."""
    value = normalize_activity_state(state)
    for entry in node.get('activity') or []:
        if isinstance(entry, list) and len(entry) > 2 and entry[2] == 'running':
            entry[2] = value


def activity_rows(items, limit=ACTIVITY_LIMIT):
    """Merge adapter activity samples, normalize them and keep the newest window."""
    entries = []
    for item in items:
        if not isinstance(item, dict):
            continue
        for entry in item.get('activity') or []:
            if not isinstance(entry, (list, tuple)) or len(entry) < 3:
                continue
            at, kind, state = entry[:3]
            if not isinstance(at, (int, float)) or isinstance(at, bool) or at <= 0:
                continue
            entries.append([int(at), 'thinking' if kind == 'thinking' else 'tool',
                            normalize_activity_state(state)])
    entries.sort(key=lambda x: x[0])
    return entries[-limit:]
