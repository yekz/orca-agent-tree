"""Read-only OpenCode round history for Agent Tree. Include sanitized command summaries."""
from activity import activity_rows, command_text
import re
import sqlite3
import time
from contextlib import closing
from pathlib import Path

DB = Path.home() / ".local/share/opencode/opencode.db"
OUTCOMES = {"succeeded": "completed", "failed": "failed", "cancelled": "interrupted",
            "canceled": "interrupted", "interrupted": "interrupted"}
ERRORS = {"provider.quota": "provider.quota", "provider.auth": "provider.auth"}
SECRET = re.compile(r"""(?ix)
    (?:password|passwd|secret|bearer|authorization|cookie|api[_ -]?key|token|密钥|密码|口令|令牌)\b.*
    |(?:sk-|gh[pousr]_|github_pat_|AKIA|AIza)[a-z0-9_./+=-]{6,}
    |[a-z0-9_./+=-]{40,}|https?://\S+|-----BEGIN\b.*
""")


def safe(value, limit=120):
    text = SECRET.sub("〔…〕", " ".join(str(value or "").split()))
    return text[:limit] + ("…" if len(text) > limit else "")


def _read(db, cutoff):
    viewed_column = "time_viewed" if any(c[1]=="time_viewed" for c in db.execute("pragma table_info(session_v2)")) else "NULL"
    sessions = db.execute(f"""
        SELECT directory,id,title,time_busy,time_idle,idle_outcome,json_extract(model,'$.id'),json_extract(model,'$.variant'),{viewed_column}
        FROM session_v2 WHERE time_updated >= ? AND time_archived IS NULL
        ORDER BY time_updated DESC
    """, (cutoff,))
    nodes = []
    for directory, sid, title, busy, idle, outcome, model, variant, viewed in sessions:
        turns = []
        for mid, kind, start, last, prompt, mid_model, effort, result, error, tokens, elapsed in db.execute("""
            SELECT id,type,time_created,time_updated,
                CASE WHEN type='user' THEN substr(json_extract(data,'$.text'),1,600) END,
                CASE WHEN type='assistant' THEN json_extract(data,'$.model.id') END,
                CASE WHEN type='assistant' THEN json_extract(data,'$.model.variant') END,
                CASE WHEN type='idle' THEN json_extract(data,'$.outcome') END,
                CASE WHEN type='idle' THEN json_extract(data,'$.error.type') END,
                json_extract(data,'$.tokens.output'),
                json_extract(data,'$.time.completed') - json_extract(data,'$.time.streamed')
            FROM session_message WHERE session_id=? AND type IN ('user','assistant','idle')
            ORDER BY seq
        """, (sid,)):
            if kind == 'user':
                label = safe(title, 100) or 'OpenCode'
                i = len(turns) + 1
                turns.append(dict(id=f'open:{sid}:{mid}', parent=None, project=Path(directory or ".").name,workspace=directory,sid=sid, session_title=label,
                                  title=f'{label} · #{i}', source='OpenCode', model='',
                                  status='unknown', start=start, last=start, detail=safe(prompt, 240),
                                  logs=[], count=0, steps=0, decodeTokens=0, decodeMs=0))
            if not turns:
                continue
            turn = turns[-1]
            turn['last'] = max(turn['last'], last or start)
            if kind == 'assistant':
                turn['steps'] += 1
                if isinstance(tokens, (int, float)) and tokens > 0 and isinstance(elapsed, (int, float)) and elapsed > 0:
                    turn['decodeTokens'] += tokens
                    turn['decodeMs'] += elapsed
            if mid_model:
                turn['model'] = safe(mid_model)
                turn['effort'] = effort
            if kind == 'idle':
                turn['status'] = OUTCOMES.get(result, 'idle')
                if error in ERRORS:
                    turn['detail'] = ERRORS[error] + ' · ' + turn['detail']
        if not turns:
            continue
        turn = turns[-1]
        if viewed_column != "NULL" and idle and idle >= (busy or 0) and idle >= turn['start']:
            turn['nativeUnread'] = (viewed or 0) < idle
        turn['model'] = turn['model'] or safe(model)
        if not turn.get('effort') and turn['model']==model: turn['effort']=variant
        if (busy or 0) > (idle or 0) and busy >= turn['start'] - 5000:
            turn['status'] = 'running'
            row=db.execute('''SELECT json_extract(p.data,'$.text') FROM session_part p
                JOIN session_message m ON m.id=p.message_id AND p.session_id=m.session_id
                WHERE p.session_id=? AND m.type='assistant' AND p.type='text' AND m.time_created>=?
                ORDER BY m.seq DESC,p.ordinal DESC LIMIT 1''',(sid,turn['start'])).fetchone()
            if row:turn['preview']=row[0]
        elif (idle or 0) >= turn['start'] and turn['status'] == 'unknown':
            turn['status'] = OUTCOMES.get(outcome, 'idle')
            turn['last'] = max(idle, turn['last'])
        index = len(turns)-1
        for start, last, name, state, command in db.execute("""
            SELECT time_created,time_updated,json_extract(data,'$.name'),
                   json_extract(data,'$.state.status'),coalesce(json_extract(data,'$.state.input.command'),json_extract(data,'$.input.command'))
            FROM session_part WHERE session_id=? AND type='tool'
            ORDER BY time_created DESC, ordinal DESC
        """, (sid,)):
            while index >= 0 and turns[index]['start'] > start:
                index -= 1
            if index < 0:
                break
            turn = turns[index]
            turn['count'] += 1
            turn['last'] = max(turn['last'], last or start)
            turn['logs'].append(dict(time=last or start, command=command_text(command), name=safe(name, 60) or 'tool',
                                     state=safe(state, 30) or 'unknown'))
        thinking = db.execute("""
            SELECT time_created, time_updated
            FROM session_part
            WHERE session_id=? AND type='reasoning' AND time_updated>=?
            ORDER BY time_updated DESC LIMIT 400
        """, (sid, turns[0]['start'] - 1000)).fetchall() if turns else []
        thinking = [row[0] or row[1] for row in thinking if row[0] or row[1]]
        for index, turn in enumerate(turns):
            bound = turns[index + 1]['start'] if index + 1 < len(turns) else None
            turn['logs'] = sorted(turn['logs'], key=lambda x:x['time'], reverse=True)[:40]
            samples = [[at, 'thinking', 'completed'] for at in thinking
                       if at >= turn['start'] and (bound is None or at < bound)]
            samples += [[log['time'], 'tool', log['state']] for log in turn['logs']]
            activity = activity_rows([dict(activity=samples)])
            if activity:
                turn['activity'] = activity
            nodes.append(turn)
    return sorted(nodes, key=lambda x:x['start'], reverse=True)


def collect():
    if not DB.is_file():
        return []
    with closing(sqlite3.connect(DB.as_uri() + '?mode=ro', uri=True, timeout=.6)) as db:
        db.execute('BEGIN')
        return _read(db, int((time.time() - 30*86400)*1000))
