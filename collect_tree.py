import sqlite3,json,re,time,threading,os,hashlib,datetime
from contextlib import closing
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import dsh
import dsh_bridge
import bot_watch
from progress import steps_progress
from activity import activity_rows, command_text, record_activity, record_thinking, record_worker_tool
codex_home=Path(os.getenv("CODEX_HOME") or Path.home()/".codex").resolve()
# Static registration only. Adapters must never be loaded from the monitored workspace.
ADAPTERS = ("open_watch", "codex_watch", "antigravity_watch", "qoder_watch", "trae_watch")
def now(): return int(time.time()*1000)
def clean(s):
    s=re.sub(r'(?i)(?:bearer\s+|(?:token|password|secret|api[_-]?key|密码|密钥)\s*[:=：]\s*|sk-)\S+','[…]',str(s or ''))
    return re.sub(r'[A-Za-z0-9_/-]{55,}','…',s)[:500]
def status(s):
    return {'waiting':'waiting','blocked':'blocked','awaiting_input':'waiting','awaiting_approval':'waiting','working':'running','completed':'completed','running':'running','failed':'failed','interrupted':'interrupted','cancelled':'interrupted','error':'failed'}.get(s,'unknown')

def branch_at(workspace):
    """Read only a local worktree HEAD. Never run git or follow a remote gitdir."""
    def local(path):
        return path.is_absolute() and not str(path).startswith(("//", "\\\\"))
    def first_line(path):
        if path.is_symlink() or not path.is_file():
            return ""
        with path.open(encoding="utf8") as stream:
            return stream.readline(1024).strip()

    try:
        cwd = Path(str(workspace).split("::")[-1])
        if not local(cwd):
            return None
        for folder in (cwd, *cwd.parents):
            marker = folder / ".git"
            if marker.is_symlink():
                return None
            if marker.is_dir():
                gitdir = marker
            elif marker.is_file():
                link = first_line(marker)
                if not link.startswith("gitdir: "):
                    return None
                gitdir = folder / link[8:]
                if not local(gitdir) or gitdir.parent.name != "worktrees":
                    return None
                if Path(first_line(gitdir / "gitdir")) != marker:
                    return None
            else:
                continue
            ref = first_line(gitdir / "HEAD")
            if ref.startswith("ref: refs/heads/"):
                return ref[16:]
            return None
    except (OSError, ValueError):
        return None


def metrics(items, cache, fallback=None):
    latest = items[-1]
    path = latest.get("worktree") or latest.get("workspace") or ""
    if path not in cache:
        cache[path] = branch_at(path)
    result = {}
    branch = cache[path] or fallback
    if branch:
        result["branch"] = clean(branch)[:160]
    turns = latest.get("turnCount")
    if latest["source"] == "OpenCode":
        turns = len(items)
    if type(turns) is int and turns > 0:
        result["turns"] = turns
    steps = [r.get("steps") for r in items]
    if all(type(v) is int and v >= 0 for v in steps):
        result["steps"] = sum(steps)
    tokens, millis = 0, 0
    for r in items:
        t, ms = r.get("decodeTokens"), r.get("decodeMs")
        if type(t) in (int, float) and type(ms) in (int, float) and t > 0 and ms > 0:
            tokens += t
            millis += ms
    if millis:
        result["tps"] = tokens * 1000 / millis
    return result


def orca_context(body):
    context = body.get("contextUsage") or {}
    used = context.get("used") or {}
    if used.get("usedTokens") is not None and used.get("windowTokens"):
        return used
    usage = used.get("usage") or {}
    window = (context.get("window") or {}).get("tokens")
    if isinstance(usage.get("inputTokens"), (float, int)) and window:
        total = sum(usage.get(key) or 0 for key in (
            "inputTokens", "cacheReadInputTokens", "cacheCreationInputTokens", "outputTokens"))
        return dict(usedTokens=total, windowTokens=window, estimated=True)
    return {}


def selected_model(session):
    model = (session.get("options") or {}).get("model")
    if not isinstance(model, str):
        return ""
    if model.startswith("["):
        try:
            pair = json.loads(model)
            if isinstance(pair, list) and len(pair)==2 and all(isinstance(x,str) for x in pair):
                return " / ".join(pair)
        except ValueError:
            pass
        return ""
    return model


def dispatch_links(path):
    """Latest native dispatch per worker. Never infer ancestry from prompt text."""
    links={}
    try:
        with closing(sqlite3.connect(path.as_uri()+'?mode=ro',uri=True,timeout=.15)) as db:
            for child,parent,title,model,effort in db.execute("""
                select c.assignee_orca_session_id,
                    coalesce(nullif(c.creator_orca_session_id,''),p.assignee_orca_session_id,
                        case when c.creator_dispatch_id is null and c.depth<=1 then r.coordinator_orca_session_id end),
                    coalesce(nullif(t.display_name,''),t.task_title),
                    case when json_valid(w.start_options) then json_extract(w.start_options,'$.launch.effective.model') end,
                    case when json_valid(w.start_options) then json_extract(w.start_options,'$.launch.effective.effort') end
                from dispatch_contexts c left join runs r on r.id=c.run_id
                left join dispatch_contexts p on p.id=c.creator_dispatch_id and p.run_id=c.run_id
                left join tasks t on t.id=c.task_id
                left join worker_dispatches w on w.dispatch_id=c.id
                where c.assignee_orca_session_id is not null order by c.created_at desc,c.rowid desc
            """):
                if child and child not in links:
                    links[child]=(parent,title,selected_model({'options':{'model':model}}),effort)
    except sqlite3.Error:
        return {}
    return links


def open_chats(parts):
    return {tab['entityId'] for key,tabs in parts.items() if key[0]=='unifiedTabs'
            for tab in tabs if tab.get('contentType')=='agent-session' and tab.get('entityId')}


def filter_closed(data,opened):
    # Keep independently open workers even when their coordinator tab has closed.
    hidden={n['id'] for n in data['nodes'] if n['source']=='Orca'
            and n['id'].removeprefix('Orca:') not in opened}
    for n in data['nodes']:
        if n['source']=='Orca' and n['parent'] in hidden:n['parent']=None
    while True:
        descendants={n['id'] for n in data['nodes'] if n['parent'] in hidden}
        if descendants<=hidden:break
        hidden.update(descendants)
    data['nodes']=[n for n in data['nodes'] if n['id'] not in hidden]
    if data['focus'] in hidden:data['focus']=None
    return data


def recent_turns(db,opened):
    # Include quiet open tabs even after 120 newer turns in other chats.
    rows=list(db.execute("""select session_id,item_id,payload_json from journal_items
        where kind='turn' and hidden=0 order by rowid desc limit 120"""))
    for sid in sorted(opened-{row[0] for row in rows}):
        row=db.execute("""select session_id,item_id,payload_json from journal_items where
            session_id=? and kind='turn' and hidden=0 order by rowid desc limit 1""",(sid,)).fetchone()
        if row:rows.append(row)
    return rows


def record_prompt(turn, item):
    body = item.get('body') or {}
    resolution = body.get('resolution') or {}
    if resolution.get('state') != 'pending' or turn['status'] not in ('running','waiting','blocked'):
        return
    questions = body.get('questions') or []
    turn['prompt'] = dict(kind=body['kind'], time=item.get('observedAt') or turn['start'],
                          count=max(1,len(questions)) if body['kind']=='question' else 1)


def latest_reasoning(db, session_id, turn_item_id):
    """Return a redacted, bounded excerpt of the newest reasoning row."""
    row=db.execute("""select payload_json from journal_items
        where session_id=? and turn_item_id=? and hidden=0 and message_role='reasoning'
        order by rowid desc limit 1""",(session_id,turn_item_id)).fetchone()
    if not row:
        return None
    try:
        item=json.loads(row[0])
        blocks=(item.get('body') or {}).get('blocks') or []
        text=' '.join(x.get('text','') for x in blocks
                      if isinstance(x,dict) and x.get('type')=='text').strip()
        if not text:
            return None
        snippet=excerpt({'preview':text})
        return '…'+snippet[-499:] if len(snippet)>500 else snippet
    except (ValueError,TypeError,AttributeError,KeyError):
        return None


def provider_owners(sessions):
    owners = {}
    for sid, session in sessions.items():
        for link in session.get('providerHandleChain') or []:
            h = link.get('handle') or {}
            provider = h.get('agent') or h.get('provider') or session.get('provider')
            prefix = {'opencode':'OpenCode:', 'dsh':'DSH:dsh:', 'codex':'Codex:codex:',
                      'trae':'Trae:trae:', 'qoder':'Qoder:qoder:', 'qoder-cn':'Qoder CN:qoder-cn:'}.get(provider)
            key = h.get('threadId') if provider == 'codex' else h.get('nativeId')
            if prefix and key:
                owners[prefix+key] = 'Orca:'+sid
    return owners


def merge_providers(data, owners):
    index = {n['id']:n for n in data['nodes']}
    for n in data['nodes']:
        key = n.pop('mirror', None)
        if key:
            owners[key] = n['id']
            native = index.get(key)
            if native:
                for field in ('model','effort','context','steps','tps'):
                    if not n.get(field) and native.get(field):
                        n[field] = native[field]
                if n.get('engine') == 'OpenCode' and native.get('steps'):
                    n['steps'] = native['steps']
    for n in data['nodes']:
        if n['parent'] in owners and owners[n['parent']] != n['id']:
            n['parent'] = owners[n['parent']]
    hidden = set(owners)
    hidden.update(k for k in owners.values() if k not in index)
    while True:
        extra = {n['id'] for n in data['nodes'] if n['parent'] in hidden}
        if extra <= hidden:
            break
        hidden.update(extra)
    data['nodes'] = [n for n in data['nodes'] if n['id'] not in hidden]
    return data


_AGY_EFFORTS = ('xhigh', 'extra-high', 'very-high', 'minimal', 'medium', 'high', 'low', 'none')
_AGY_CACHE = {}
_ENGINES = {'opencode':'OpenCode', 'dsh':'DSH', 'codex':'Codex', 'antigravity':'Antigravity',
            'trae':'Trae', 'qoder':'Qoder', 'qoder-cn':'Qoder CN'}


def split_agy_model(raw):
    if not isinstance(raw, str):
        return '', None
    value = raw.strip()
    lower = value.lower()
    for suffix in _AGY_EFFORTS:
        if lower.endswith('-' + suffix) and len(value) > len(suffix) + 1:
            return value[:-len(suffix) - 1], suffix
    return value, None


def agy_cursor_effort(links):
    for link in reversed(links or ()):
        handle = (link or {}).get('handle') or {}
        if handle.get('agent') not in (None, 'antigravity'):
            continue
        cursor = handle.get('resumeCursor')
        if not isinstance(cursor, str) or not cursor.startswith('{'):
            continue
        try:
            model = json.loads(cursor).get('model')
        except ValueError:
            continue
        _, effort = split_agy_model(model)
        if effort:
            return effort
    return None


def agy_subagent_meta(base, parent_sid, sub_id, window_hint=None):
    """Read bounded model/context/step metadata from Orca's local Antigravity transcript."""
    if not isinstance(parent_sid, str) or not parent_sid or not isinstance(sub_id, str):
        return {}
    if not re.fullmatch(r'[0-9a-fA-F-]{36}', sub_id):
        return {}
    bucket = hashlib.sha256(parent_sid.encode()).hexdigest()[:32]
    path = base / 'agy-sessions' / bucket / 'brain' / sub_id / '.system_generated' / 'logs' / 'transcript.jsonl'
    try:
        if path.is_symlink() or not path.is_file():
            return {}
        st = path.stat()
    except OSError:
        return {}
    key = (str(path), st.st_mtime_ns, st.st_size, window_hint)
    cached = _AGY_CACHE.get(key)
    if cached is not None:
        return dict(cached)
    steps = 0
    raw_model = ''
    used = None
    last_ts = 0
    try:
        with path.open('rb', buffering=65536) as stream:
            for line in stream:
                if b'"PLANNER_RESPONSE"' not in line[:400]:
                    continue
                try:
                    rec = json.loads(line)
                except ValueError:
                    continue
                if rec.get('type') != 'PLANNER_RESPONSE':
                    continue
                steps += 1
                if isinstance(rec.get('model'), str) and rec['model'].strip():
                    raw_model = rec['model'].strip()
                in_tok = rec.get('input_tokens')
                cache_tok = rec.get('cache_read_tokens')
                out_tok = rec.get('output_tokens')
                if any(isinstance(v, (int, float)) and not isinstance(v, bool) for v in (in_tok, cache_tok, out_tok)):
                    total = sum(int(v) for v in (in_tok, cache_tok, out_tok)
                                if isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0)
                    if total > 0:
                        used = total
                ts = rec.get('created_at')
                if isinstance(ts, str) and ts:
                    try:
                        t = int(datetime.datetime.fromisoformat(ts.replace('Z', '+00:00')).timestamp() * 1000)
                        last_ts = max(last_ts, t)
                    except ValueError:
                        pass
    except OSError:
        return {}
    model, effort = split_agy_model(raw_model)
    result = {}
    if model:
        result['model'] = model
    if effort:
        result['effort'] = effort
    if steps > 0:
        result['steps'] = steps
    if used is not None:
        if model.lower().startswith('gemini'):
            window = 1048576
        elif isinstance(window_hint, (int, float)) and window_hint > 0 and not model:
            window = int(window_hint)
        else:
            window = None
        if window:
            result['context'] = dict(usedTokens=used, windowTokens=window, estimated=True)
    if last_ts:
        result['last'] = last_ts
    if len(_AGY_CACHE) > 256:
        _AGY_CACHE.clear()
    _AGY_CACHE[key] = result
    return dict(result)


def orca(opened=frozenset(), owners=None):
    base=Path(os.environ.get('ORCA_USER_DATA_PATH') or dsh.orca_base())
    db=base/'agent-session-domain.db'
    with closing(sqlite3.connect(db.as_uri()+'?mode=ro',uri=True,timeout=.6)) as d:
        d.execute('begin')
        has_producer=any(c[1]=='producer_agent_id' for c in d.execute("pragma table_info(journal_items)"))
        root_only=' and producer_agent_id is null' if has_producer else ''
        sessions={k:json.loads(v) for k,v in d.execute('select session_id,record_json from agent_session_records')}
        if owners is not None:owners.update(provider_owners(sessions))
        counts=dict(d.execute("select session_id,count(*) from journal_items where kind='turn' and hidden=0 group by session_id"))
        turns={}; commands=[]; native={}; threads={}
        links_by_child=dispatch_links(db.with_name("orchestration.db"))
        for sid,key,data in recent_turns(d,opened):
            b=json.loads(data)['body']
            ss=sessions.get(sid,{})
            project=ss.get('location',{}).get('workspaceId','').replace('\\','/').split('/')[-1]
            project='@workspace' if project==Path.home().name else project
            links=ss.get('providerHandleChain') or []
            handles={x.get('handle',{}).get('threadId') for x in links}
            fallback=next(iter(handles)) if len(handles)==1 else None
            start=b.get('startedAt') or b.get('requestedAt') or 0
            effort=(ss.get('options') or {}).get('effort')
            if not effort and ss.get('provider')=='antigravity':
                effort=agy_cursor_effort(links)
            turns[key]=dict(turnCount=counts.get(sid),effort=effort,context=orca_context(b),chatName=ss.get('conversationName'),provider=ss.get('provider'),nativeId=(links[-1].get('handle') or {}).get('nativeId') if links else None,fallback=fallback,sid=sid,project=project,workspace=ss.get('location',{}).get('workspaceId') or project,id=key,parent=None,title=project or 'Orca',source='Orca',model=selected_model(ss),status=status(b.get('state')),start=start,last=b.get('completedAt') or start,detail='',logs=[],count=0,uid=b.get('userItemId'),tid=b.get('turnId'))
            if ss.get('provider')=='codex' and (ss.get('options') or {}).get('serviceTier')=='priority':
                turns[key]['fast']=True
        for turn in turns.values():
            link=links_by_child.get(turn['sid'])
            if link:
                parent,title,model,effort=link
                turn.update(dispatchParent=parent,dispatchTitle=title,
                            model=turn['model'] or model,effort=turn['effort'] or effort)
        # Orca workers communicate through orchestration mail, so many run with
        # reasoning/tool rows but no assistant prose until the final report.
        # Keep the newest reasoning excerpt per dispatched worker turn only.
        for turn in turns.values():
            if not turn.get('dispatchParent'):
                continue
            snippet=latest_reasoning(d,turn['sid'],turn['id'])
            if snippet:
                turn['reasoning']=snippet
        for parent,count in d.execute(f"select turn_item_id,count(*) from journal_items where hidden=0 and message_role='reasoning'{root_only} group by turn_item_id"):
            if parent in turns:
                record_thinking(turns[parent],count)
        # Only timestamps are kept for the sparkline; the reasoning text is never sent here.
        for parent,at in d.execute(f"""select turn_item_id, json_extract(payload_json,'$.observedAt')
            from (select * from journal_items where hidden=0 and message_role='reasoning'{root_only}
                  order by rowid desc limit 1600)
            where json_extract(payload_json,'$.observedAt')>=?""",(now()-12*60*1000,)):
            if parent in turns:
                record_activity(turns[parent],at,'thinking')
        for parent,payload in d.execute("select turn_item_id,payload_json from journal_items where hidden=0 and kind in ('question','approval') order by rowid"):
            if parent in turns:
                record_prompt(turns[parent],json.loads(payload))
        by_user={v['uid']:v for v in turns.values() if v['uid']}
        for key,parent,tid,kind,role,data in d.execute(f"""select item_id,turn_item_id,codex_thread_id,kind,message_role,payload_json from journal_items where hidden=0{root_only} and (kind='tool-call' or message_role in ('user','assistant') or codex_thread_id is not null or item_id like 'orca:subagent%') order by rowid desc limit 12000"""):
            v=turns.get(parent)
            if key in by_user:
                u=by_user[key]
                desc=' '.join(x.get('text','') for x in json.loads(data)['body'].get('blocks',[]) if x.get('type')=='text')
                if u.get('dispatchParent') and desc.startswith('You are working inside Orca, a multi-agent IDE. You are a dispatched worker.'):
                    desc=''
                u['detail']=clean(desc)
                u['userText']=excerpt(dict(preview=desc))[:1500]
                if desc:u['title']+=' · '+clean(' '.join(desc.split()))[:42]
            if not v:continue
            if tid and not key.startswith('orca:subagent'):v['thread']=tid
            if tid and not key.startswith('orca:subagent'):threads.setdefault('codex:'+tid,{})[parent]=v
            a=json.loads(data);b=a['body'];t=a.get('observedAt') or v['start']
            v['last']=max(t,v['last'])
            if role=='user' and key!=v.get('uid') and v.get('paragraphs',0)<8:
                text=' '.join(x.get('text','') for x in b.get('blocks',[]) if x.get('type')=='text')
                if text.strip() and len(v.get('followups',[]))<8:
                    v.setdefault('followups',[]).insert(0,(v.get('paragraphs',0),excerpt(dict(preview=text))[:1500]))
            if role=='assistant' and v.get('paragraphs',0)<8 and len(v.get('preview',''))<4096:
                message=' '.join(x.get('text','') for x in b.get('blocks',[]) if x.get('type')=='text').strip()
                if message and message!='Viewed image':
                    v['preview']=message+('\n\n---\n\n'+v['preview'] if v.get('preview') else '')
                    v['paragraphs']=v.get('paragraphs',0)+1
            if kind=='tool-call':
                name=b.get('name','Tool')
                cmd=(b.get('input') or {}).get('command','') if isinstance(b.get('input'),dict) else ''
                if not isinstance(cmd,str):cmd=''
                if re.search(r'(?i)\bopencode(?:\.exe)?\s+run\s+(?!--help)',cmd or ''):
                    commands.append((t,cmd,parent))
                    name='OpenCode · @assignments'
                v['count']+=1
                if not v.get('progress'):
                    proj=steps_progress(b,clean)
                    if proj:v['progress']=proj
                record_worker_tool(v,b)
                record_activity(v,t,'tool',b.get('state','unknown'))
                if len(v['logs'])<40:v['logs'].append(dict(time=t,name=name,command=command_text(b.get('input')),state=b.get('state','unknown')))
            elif key.startswith('orca:subagent'):
                for x in b.get('blocks',[]):
                    if x.get('type')=='subagent' and isinstance(x.get('id'),str) and x['id']:
                        native.setdefault(x['id'],(parent,x,dict(logs=[],count=0,last=0)))
        if has_producer and native:
            sub_targets={}
            parent_sids=set()
            for sub_id,(parent,x,sub) in native.items():
                pturn=turns.get(parent)
                if not pturn:continue
                psid=pturn['sid']
                parent_sids.add(psid)
                sub['start']=x.get('startedAt') or pturn['start']
                sub['_running']=status(x.get('state'))=='running'
                sub_targets[(psid,sub_id)]=sub
            if parent_sids and sub_targets:
                sids_list=sorted(parent_sids)
                subs_list=sorted({sub_id for _,sub_id in sub_targets})
                s_ph=','.join('?'*len(sids_list))
                a_ph=','.join('?'*len(subs_list))
                for psid,sub_id,kind,role,data in d.execute(f"""select session_id,producer_agent_id,kind,message_role,payload_json
                    from journal_items
                    where session_id in ({s_ph}) and hidden=0 and producer_agent_id in ({a_ph})
                      and (kind='tool-call' or message_role in ('user','assistant','reasoning'))
                    order by ordinal desc,rowid desc""",sids_list+subs_list):
                    sub=sub_targets.get((psid,sub_id))
                    if not sub:continue
                    try:
                        a=json.loads(data);b=a.get('body') or {}
                    except (ValueError,TypeError,AttributeError):
                        continue
                    t=a.get('observedAt') or sub['start']
                    sub['last']=max(t,sub['last'])
                    if kind=='tool-call':
                        name=b.get('name','Tool')
                        st_val=b.get('state','unknown')
                        sub['count']+=1
                        if not sub.get('progress'):
                            proj=steps_progress(b,clean)
                            if proj:sub['progress']=proj
                        record_worker_tool(sub,b)
                        record_activity(sub,t,'tool',st_val)
                        if len(sub['logs'])<40:
                            sub['logs'].append(dict(time=t,name=name,command=command_text(b.get('input')),state=st_val))
                    elif role=='reasoning':
                        sub['_thinking']=sub.get('_thinking',0)+1
                        record_activity(sub,t,'thinking')
                        if sub.get('_running') and 'reasoning' not in sub:
                            blocks=b.get('blocks') or []
                            text=' '.join(z.get('text','') for z in blocks if isinstance(z,dict) and z.get('type')=='text').strip()
                            if text:
                                snippet=excerpt({'preview':text})
                                sub['reasoning']='…'+snippet[-499:] if len(snippet)>500 else snippet
                    elif role=='assistant' and sub.get('paragraphs',0)<8 and len(sub.get('preview',''))<4096:
                        blocks=b.get('blocks') or []
                        message=' '.join(z.get('text','') for z in blocks if isinstance(z,dict) and z.get('type')=='text').strip()
                        if message and message!='Viewed image':
                            sub['preview']=message+('\n\n---\n\n'+sub['preview'] if sub.get('preview') else '')
                            sub['paragraphs']=sub.get('paragraphs',0)+1
                    elif role=='user' and 'userText' not in sub:
                        blocks=b.get('blocks') or []
                        text=' '.join(z.get('text','') for z in blocks if isinstance(z,dict) and z.get('type')=='text').strip()
                        if text:
                            sub['userText']=excerpt(dict(preview=text))[:1500]
            for sub_id,(parent,x,sub) in native.items():
                thinking=sub.pop('_thinking',0)
                sub.pop('_running',None)
                sub.pop('paragraphs',None)
                if thinking:
                    record_thinking(sub,thinking)
                pturn=turns.get(parent)
                if not pturn:continue
                is_agy=pturn.get('provider')=='antigravity' or str(x.get('run') or '').startswith('acp-child-run:')
                if is_agy:
                    window_hint=(pturn.get('context') or {}).get('windowTokens')
                    meta=agy_subagent_meta(base,pturn['sid'],sub_id,window_hint)
                    for field in ('model','effort','context','steps'):
                        if meta.get(field) is not None and not sub.get(field):
                            sub[field]=meta[field]
                    if meta.get('last'):
                        sub['last']=max(sub.get('last') or 0,meta['last'])
    return turns,commands,native,threads

def match(v,calls):
    candidates=[]
    for t,cmd,parent in calls:
        if abs(v['start']-t)>15000:continue
        sid=re.search(r"""(?:-s|--session)[ =]+["']?(ses_\w+)""",cmd)
        if sid and sid[1]!=v['sid']:continue
        if not sid and ('--title' in cmd and v['session_title'] not in cmd):continue
        if not sid and not (v['session_title'] and v['session_title'] in cmd or v['detail'][:15] and v['detail'][:15] in cmd):continue
        candidates.append(parent)
    return candidates[0] if len(candidates)==1 else None

def tree():
    warnings=[]
    try: opened=open_chats(dsh.profile_parts())
    except (OSError,sqlite3.Error,ValueError,TypeError,KeyError,AttributeError):
        opened=set()
    owners={}
    try: nodes,calls,native,threads=orca(opened,owners)
    except Exception as e:
        nodes,calls,native,threads={},[],{},{}
        warnings.append('Orca @readError '+type(e).__name__)
    for mod in ADAPTERS:
        try:
            items=__import__(mod).collect()
            for row in items:
                v=dict(row)
                if mod=='open_watch':
                    v['parent']=match(v,calls) or v['parent']
                elif mod=='codex_watch' and v['id'] in threads and not v['parent']:continue
                elif mod=='codex_watch' and v['parent'] in threads:
                    group=list(threads[v['parent']].values())
                    eligible=[g for g in group if g['start']<=v['start']]
                    v['parent']=next((g['id'] for g in group if g['tid'] and g['tid']==v.get('root_turn_id')),max(eligible,key=lambda g:g['start'])['id'] if eligible else None)
                nodes[v['id']]=v
        except Exception as e:warnings.append(mod+' @readError '+type(e).__name__)
    for raw_k,entry in native.items():
        parent,x,sub=entry if len(entry)==3 else (entry[0],entry[1],{})
        if parent not in nodes:
            continue
        pnode=nodes[parent]
        sub_id=raw_k.removeprefix('codex:') if raw_k.startswith('codex:') else raw_k
        prov=pnode.get('provider')
        if 'codex:'+sub_id in nodes:
            k='codex:'+sub_id
            src='Codex'
        elif prov=='antigravity' or str(x.get('run') or '').startswith('acp-child-run:'):
            k='agy:'+sub_id
            src='Antigravity'
        else:
            k='codex:'+sub_id if prov in (None,'codex') else f'{prov}:{sub_id}'
            src=_ENGINES.get(prov,'Codex')
        v=nodes.setdefault(k,dict(id=k,source=src,origin='orca_desktop',logs=[],count=0,detail='',last=0))
        if not v.get('origin'):v['origin']='orca_desktop'
        if not v.get('project') and pnode.get('project'):v['project']=pnode['project']
        if not v.get('workspace') and pnode.get('workspace'):v['workspace']=pnode['workspace']
        v.update(parent=parent,title=x.get('label') or '@agent',start=x.get('startedAt') or pnode['start'],effort=x.get('effort') or v.get('effort') or sub.get('effort'),model=x.get('model') or v.get('model') or sub.get('model',''),status=status(x.get('state')))
        v['last']=max(v.get('last') or 0,v['start'],x.get('settledAt') or 0,sub.get('last') or 0)
        if x.get('lastMessage'):v['detail']=clean(x['lastMessage'])
        for field in ('logs','activity','count','workerActivity','context','preview','reasoning','userText','progress'):
            if not v.get(field) and sub.get(field):
                v[field]=sub[field]
        if v.get('steps') is None and sub.get('steps') is not None:
            v['steps']=sub['steps']
    try:
        items,errors=dsh.sessions(clean)
        by_id={n['id']:n for n in items}
        for v in nodes.values():
            if v.get('provider')!='dsh' or not isinstance(v.get('nativeId'),str):continue
            linked=by_id.get('dsh:'+v['nativeId'])
            if not linked:continue
            v['model']=v['model'] or linked.get('model')
            v['effort']=v.get('effort') or linked.get('effort')
            linked_progress=linked.get('progress')
            if linked_progress and (linked_progress.get('trees') or linked_progress.get('goal') or not v.get('progress')):
                v['progress']=linked_progress
            v['tasks']=linked.get('tasks',[])
            # A provider draft may still belong to the previous Orca turn.
            if not v.get('context'):v['context']=linked.get('context')
            if v.get('turnCount')==1:
                for field in ('steps','decodeTokens','decodeMs'):v[field]=linked.get(field)
        nodes.update(by_id)
        if errors:warnings.append(f'DSH · @readError ({errors})')
    except Exception as e:warnings.append('DSH @readError '+type(e).__name__)
    result=[]
    for v in nodes.values():
        if v['parent'] not in nodes:v['parent']=None
        for k in ('title','detail','model'):v[k]=clean(v.get(k))
        if v.get('prompt'):v['status']='waiting'
        if v['status']=='running' and now()-(v['last'] or 0)>300000:v['status']='unknown'
        result.append(v)
    base = Path(os.getenv('ORCA_USER_DATA_PATH') or dsh.orca_base())
    bot_watch.attach(result, base)
    data = filter_closed(sessions_tree(result,warnings),opened)
    data = bot_watch.items(merge_providers(data,owners), base, clean)
    data['dshBridge'] = dsh_bridge.status(getattr(dsh,'D',None))
    return data

def excerpt(r):
    text=r.get('preview') or ''
    if not isinstance(text,str):return ''
    from open_watch import SECRET
    # Preserve Markdown structure, redact before truncation and never expose link targets.
    text=re.sub(r'!?\[([^\]\n]*)\]\([^()\n]*\)',r'\1',text)
    value=SECRET.sub('〔…〕',text).strip()
    limit=4096
    return value if len(value)<=limit else '…'+value[1-limit:]


def read_stream(sid):
    """Read only the last message of a known local Orca chat, without shell input."""
    import subprocess
    if not re.fullmatch(r'[0-9a-fA-F-]{36}',sid):return ''
    cli=Path(os.getenv('ORCA_CLI_COMMAND',''))
    if not cli.is_absolute() and os.name=='nt':
        cli=Path(os.getenv('LOCALAPPDATA',''))/'Programs/orca/resources/bin/orca.exe'
    if not cli.is_absolute() or not cli.is_file():return ''
    try:
        raw=subprocess.check_output([str(cli),'agent','read',sid,'--limit','1','--json'],
            stdin=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=2.5,
            creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        chat=json.loads(raw)['result']
        if chat.get('kind')!='chat' or chat.get('orcaSessionId')!=sid:return ''
        last=chat['entries'][-1]
        if last.get('kind')=='message' and last.get('role')=='assistant':
            return last.get('text') or ''
    except (OSError,subprocess.SubprocessError,IndexError,ValueError,KeyError,TypeError,AttributeError):
        pass
    return ''


class Streams:
    """Keep CLI reads off the snapshot/navigation path. Owner is the snapshot thread."""
    def __init__(self,pool):
        self.pool=pool
        self.entries={}

    def update(self,sid,item,text):
        key=(sid,item)
        state=self.entries.setdefault(key,dict(value='',future=None,next=0))
        job=state['future']
        if job and job.done():
            value=job.result()
            if isinstance(value,str) and value.startswith(text) and len(value)>len(state['value']):
                state['value']=value
            state['future']=None
            if not value:state['next']=time.monotonic()+1
        if not state['future'] and time.monotonic()>=state['next']:
            state['future']=self.pool.submit(read_stream,sid)
            state['next']=time.monotonic()+.45
        return state['value'] if state['value'].startswith(text) else text


def live_previews(db,targets,streams=None):
    result={}
    active=set()
    has_tail=db.execute("select 1 from sqlite_master where type='table' and name='journal_text_tail'").fetchone()
    for key,turn in targets.items():
        sid=key[5:]
        rows=db.execute("""select epoch,item_id,payload_json from journal_items
            where session_id=? and hidden=0 and turn_item_id=? and message_role='assistant'
            order by epoch desc,ordinal desc limit 12""",(sid,turn))
        parts=[]
        for epoch,item,payload in rows:
            record=json.loads(payload)
            blocks=record['body'].get('blocks',[])
            text=' '.join(x.get('text','') for x in blocks if x.get('type')=='text')
            if not text.strip() or text.strip()=='Viewed image':continue
            if not parts:
                rev=record.get('revision',0)
                if has_tail:
                    chunks=db.execute("""select text from journal_text_tail
                        where session_id=? and epoch=? and item_id=? and seq>? order by seq""",
                        (sid,epoch,item,rev))
                    text+=''.join(chunk for chunk, in chunks)
                if streams and rev in (1,2) and now()-(record.get('observedAt') or 0)<120000:
                    active.add((sid,item))
                    text=streams.update(sid,item,text)
            parts.append(text.strip())
            if len(parts)>=8 or sum(map(len,parts))>=4096:break
        if parts:result[key]=excerpt({'preview':'\n\n---\n\n'.join(reversed(parts))})
    if streams:
        for k in set(streams.entries)-active:
            pending=streams.entries.pop(k)['future']
            if pending:pending.cancel()
    return result



def sessions_tree(rows,warnings):
    from collections import defaultdict
    import hashlib
    buckets=defaultdict(list)
    alias={}
    parents={}
    def key(r):
        return r['source']+':'+r.get('sid',r['id'])
    for r in rows:
        k=key(r)
        alias[r['id']]=k
        buckets[k].append(r)
        if r['parent']: parents[k]=r['parent']
    meta={};models={};efforts={};branches={};branch_cache={}
    try:
        db=codex_home/'state_5.sqlite'
        with closing(sqlite3.connect(db.as_uri()+'?mode=ro',uri=True,timeout=.5)) as d:
            columns={c[1] for c in d.execute("pragma table_info(threads)")}
            branch="git_branch" if "git_branch" in columns else "null"
            field="reasoning_effort" if "reasoning_effort" in columns else "null"
            for tid,name,model,effort,ref in d.execute(f"select id,name,model,{field},{branch} from threads"):
                if ref:branches[tid]=ref
                if effort:efforts[tid]=effort
                if name:meta[tid]=name
                if model:models[tid]=model
    except sqlite3.Error:pass
    out={}
    def label(v):
        return clean(' '.join(str(v or '').split()))[:100]
    def summary(r):
        extra=dict(userText=r.get('userText',''),followups=r.get('followups',[]),reply=excerpt(r)) if r.get('userText') or r.get('followups') else {}
        if r.get('reasoning'):extra['reasoning']=r['reasoning']
        return dict(start=r['start'],last=r['last'],model=r['model'],status=r['status'],count=r['count'],detail=label(r['detail']),**extra)
    goals={}
    goal_db=codex_home/'goals_1.sqlite'
    if goal_db.exists():
        try:
            with closing(sqlite3.connect(goal_db.as_uri()+'?mode=ro',uri=True,timeout=.4)) as d:
                for tid,obj,st in d.execute('select thread_id,objective,status from thread_goals'):
                    goals[tid]=dict(title=clean(obj),state={'completed':'complete'}.get(st,st))
        except sqlite3.Error:pass
    for k,items in buckets.items():
        items.sort(key=lambda r:r['start'])
        r=items[-1]
        src=r['source']
        harness=('Codex Desktop' if r.get('origin')!='orca_desktop' else 'Orca') if src=='Codex' else ('Orca' if r.get('origin')=='orca_desktop' else src)
        project=r.get('project') or '@workspace'
        if project.startswith('folder:') or project==Path.home().name:project='@workspace'

        title=r['title']
        if src=='Orca':
            for x in items:
                x['model']=models.get(x.get('thread') or x.get('fallback'),'') or x['model']
            title=r.get('chatName') or r.get('dispatchTitle') or meta.get(r.get('thread')) or next((x['detail'] for x in items if x['detail']),title)
        tid=r.get('thread') or r.get('fallback') or r['id'].removeprefix('codex:')
        if tid in goals:r['progress']=dict(goal=goals[tid])
        if src=='OpenCode':title=r['session_title']
        logs=sorted((l for x in items for l in x['logs']),key=lambda l:l['time'],reverse=True)
        live_turn=r['status'] in ('running','waiting','blocked')
        is_orca=src=='Orca' or r.get('origin')=='orca_desktop'
        if live_turn:
            logs=logs[:24]
            activity=activity_rows(items,limit=120)
            kept_rounds=items[-16:]
        elif is_orca:
            logs=logs[:8]
            activity=activity_rows(items,limit=16)
            kept_rounds=items[-16:]
        else:
            logs=logs[:2]
            activity=[]
            kept_rounds=items[-1:]
        ws=str(r.get('botGroup') or r.get('workspace') or project).split('::')[-1].replace(chr(92),'/').lower()
        if project=='@workspace':ws=project
        ctx=r.get('context') or {}
        used,window=ctx.get('usedTokens'),ctx.get('windowTokens')
        ctx=dict(used=used,window=window,**({'estimated':True} if ctx.get('estimated') else {})) if isinstance(used,(int,float)) and used>=0 and isinstance(window,(int,float)) and window>0 else None
        last_ts=max(x['last'] for x in items)
        prog=r.get('progress') or {}
        if not live_turn and not is_orca and now()-last_ts>6*3600*1000:
            prog={}
        out[k]=dict(effort=r.get('effort') or (efforts.get(tid) if src in ('Codex','Orca') else None),context=ctx,id=k,parent=alias.get(parents.get(k)),source=src,harness=harness,project=label(project),wid=hashlib.sha1(ws.encode()).hexdigest()[:14],preview=excerpt(r) if src=="Orca" or r["status"]=="running" else "",title=label(title) or '@untitled',status=r['status'],model=r['model'],start=items[0]['start'],last=last_ts,count=sum(x['count'] for x in items),logs=logs,rounds=[summary(x) for x in reversed(kept_rounds)],tasks=r.get('tasks',[]),progress=prog,total=r.get('turnCount') or len(items),failed=any(x['status']=='failed' for x in items))
        if r.get('fast'):out[k]['fast']=True
        if activity:out[k]['activity']=activity
        if src=='DSH':
            parent_key=r.get('parent')
            raw=r.get('parentRaw')
            if raw is None and isinstance(parent_key,str) and parent_key.startswith('dsh:'):
                raw=parent_key[4:]
            out[k]['parentRaw']=raw if dsh_bridge.valid_id(raw) else None
        if src=='Orca' and r.get('userText'):out[k]['userText']=r['userText']
        if r.get('workerActivity'):
            out[k]['workerActivity']=r['workerActivity']
        if r.get('messages') and (live_turn or is_orca or now()-last_ts<=6*3600*1000):
            out[k]['messages']=[[role,excerpt(dict(preview=text))] for role,text in r['messages']]
        if 'nativeUnread' in r:out[k]['nativeUnread']=r['nativeUnread']
        if out[k]['failed']:
            out[k]['failedAt']=max(x['start'] for x in items if x['status']=='failed')
        if r['status']=='running':
            if src=='Orca':out[k]['_turn']=r['id']
            started=r.get('turnStart',r['start'])
            if isinstance(started,(int,float)) and started>0:out[k]['turnStart']=started
        fallback=branches.get(tid) if src in ("Orca","Codex") else None
        if r.get('prompt'):out[k]['prompt']=r['prompt']
        engines = {'opencode':'OpenCode', 'dsh':'DSH', 'codex':'Codex', 'antigravity':'Antigravity',
                   'trae':'Trae', 'qoder':'Qoder', 'qoder-cn':'Qoder CN'}
        if src=='Orca' and r.get('provider') in engines:
            engine = engines[r['provider']]
            out[k]['engine'] = engine
            mirrors = {'DSH':'DSH:dsh:', 'OpenCode':'OpenCode:', 'Trae':'Trae:trae:',
                       'Qoder':'Qoder:qoder:', 'Qoder CN':'Qoder CN:qoder-cn:'}
            if engine in mirrors and r.get('nativeId'):
                out[k]['mirror'] = mirrors[engine] + r['nativeId']
        if src=='Orca':
            out[k]['workspace']=label(r.get('spaceName') or out[k].get('branch') or '')
            out[k]['wid']=hashlib.sha1(str(r.get('spaceKey') or ws).encode()).hexdigest()[:14]
        if r.get('bot'):out[k]['bot']=dict(r['bot'])
        out[k].update(metrics(items,branch_cache,fallback))
        if src=='Orca' and not out[k]['workspace']:
            out[k]['workspace']=out[k].get('branch') or label(r.get('workspace','').replace(chr(92),'/').split('/')[-1])
        if src=='Orca' and r.get('dispatchParent'):
            parent='Orca:'+r['dispatchParent']
            if parent in buckets and parent!=k:
                out[k]['parent']=parent
    for n in out.values():
        seen={n['id']}
        p=n
        while p['parent']:
            if p['parent'] in seen:
                n['parent']=None
                break
            seen.add(p['parent'])
            p=out[p['parent']]
    try:focused=dsh.active()
    except Exception:focused=None
    try:credits=dsh.quota()
    except Exception:credits=None
    return dict(time=now(),focus=focused,credits=credits,warnings=warnings,nodes=sorted(out.values(),key=lambda x:x['last'],reverse=True))

def serve():
    import navigation
    from concurrent.futures import ThreadPoolExecutor
    available={}
    output_lock=threading.Lock()
    cancel=threading.Event()

    def respond(seq, result):
        line=json.dumps([seq,result],ensure_ascii=False,separators=(',',':'))
        with output_lock:
            print(line,flush=True)

    targets={}
    def latest(current):
        try:
            if not current:return {}
            db=Path(os.environ.get('ORCA_USER_DATA_PATH') or dsh.orca_base())/'agent-session-domain.db'
            with closing(sqlite3.connect(db.as_uri()+'?mode=ro',uri=True,timeout=.08)) as d:
                d.execute("begin")
                changed=[]
                for key,turn in current.items():
                    row=d.execute('''select item_id from journal_items where session_id=?
                        and kind='turn' and hidden=0 order by epoch desc,ordinal desc limit 1''',(key[5:],)).fetchone()
                    if row and row[0]!=turn:changed.append(key)
                values=live_previews(d,{k:v for k,v in current.items() if k not in changed},streams)
                if changed:values['@reset']=changed
                return values
        except (sqlite3.Error,ValueError,TypeError,AttributeError,KeyError):
            return {}

    def previews(seq):
        result=latest(targets)
        try:result['@focus']=dsh.active()
        except Exception:pass
        respond(seq,result)

    def snapshot(seq):
        nonlocal available,targets
        try:
            data=tree()
            targets={n['id']:n.pop('_turn') for n in data['nodes'] if '_turn' in n}
            fresh=latest(targets)
            for node in data['nodes']:
                if node['id'] in fresh.get('@reset',[]):node['preview']=''
                elif node['id'] in fresh:node['preview']=fresh[node['id']]
            data['dshBridge']=navigation.annotate(data['nodes'],dsh.D)
            available={n['id']:n for n in data['nodes'] if n.get('canOpen') or n['source']=='Orca'}
            budget=180000
            for node in data['nodes']:
                for turn in node['rounds']:
                    if 'reply' not in turn:continue
                    size=len(json.dumps(turn,ensure_ascii=False).encode())
                    if size<=budget:budget-=size
                    else:
                        for field in ('reply','followups','userText'):turn.pop(field,None)
            if len(json.dumps(data,ensure_ascii=False,separators=(',',':')).encode())>930000:
                for n in data['nodes']:
                    n['logs']=n['logs'][:5]
                    n['rounds']=n['rounds'][:3]
                    n['activity']=n.get('activity',[])[-40:]
                data['warnings'].append('@activity ×5 · @history ×3')
            respond(seq,data)
        except Exception as exc:
            respond(seq,dict(error=type(exc).__name__))

    def remote_focus(seq, titles):
        index = -1
        try:
            if os.name == 'nt' and titles:
                index = navigation.invoke(dict(candidates=titles), probe=True)-10
        finally:
            respond(seq, index)

    def navigate(seq,target,event,prepare):
        try:
            if isinstance(prepare,dict) and prepare.get('remote'):
                opened=False
                if not event.is_set() and navigation.invoke(prepare)==0:
                    for delay in (.08,.15,.25,.4,.6,.8):
                        if event.wait(delay):break
                        if navigation.invoke(prepare,probe=True)==5:
                            opened=True
                            break
                respond(seq,dict(opened=opened,cancelled=event.is_set()))
                return
            if prepare:
                spec=navigation.tab_spec(target["id"]) if target and target["source"]=="Orca" else None
                respond(seq,dict(workspaceId=spec["workspaceId"],switchProject=spec["switchProject"]) if spec else {})
                return
            opened=bool(target and navigation.open_node(target,event))
            respond(seq,dict(opened=opened,cancelled=event.is_set()))
        except Exception:
            respond(seq,dict(opened=False,cancelled=event.is_set()))

    with ThreadPoolExecutor(2) as pool, ThreadPoolExecutor(1) as reader, ThreadPoolExecutor(1) as navigator:
        streams=Streams(pool)
        navigator.submit(navigation.warm)
        for line in sys.stdin:
            seq,key,prepare=json.loads(line)
            if key is None and prepare=='previews':
                reader.submit(previews,seq)
            elif key is None and isinstance(prepare,list):
                navigator.submit(remote_focus,seq,prepare)
            elif key is None:
                reader.submit(snapshot,seq)
            else:
                cancel.set()
                cancel=threading.Event()
                navigator.submit(navigate,seq,available.get(key),cancel,prepare)
        cancel.set()


if __name__=='__main__':
    serve()
