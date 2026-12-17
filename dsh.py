"""Local DSH projections and last saved Orca focus. No account credentials."""
from progress import project as progress_data
import json,os,sqlite3,time,re
from pathlib import Path
from contextlib import closing
D=Path(os.getenv('DSH_HOME') or Path.home()/'.dsh')
cache={}

def raw_id(node_id):
    """Return the raw native id from a public DSH:dsh:<raw> node id."""
    import dsh_bridge
    return dsh_bridge.parse_node_id(node_id)

def orca_base():
    import sys
    if sys.platform=="darwin":return Path.home()/"Library/Application Support/orca"
    return Path(os.getenv("APPDATA") or os.getenv("XDG_CONFIG_HOME") or Path.home()/".config")/"orca"

def profile_parts():
    base=Path(os.getenv('ORCA_USER_DATA_PATH') or orca_base())
    p=base/'profiles/local-default/profile-state.db'
    with closing(sqlite3.connect(p.as_uri()+'?mode=ro',uri=True,timeout=.35)) as db:
        parts={tuple(json.loads(k)):json.loads(v) for k,v in db.execute("""select part_key,payload from profile_state_document_parts where domain='workspaceSession' and json_extract(part_key,'$[0]') in ('activeWorktreeId','activeGroupIdByWorktree','tabGroups','unifiedTabs')""")}
    return parts

def active():
    return focus(profile_parts())

def focus(parts):
    w=parts.get(('activeWorktreeId',))
    g=parts.get(('activeGroupIdByWorktree',w))
    groups=parts.get(('tabGroups',w),[])
    tabs=parts.get(('unifiedTabs',w),[])
    t=next((x['activeTabId'] for x in groups if x['id']==g or not g and len(groups)==1),None)
    return next(('Orca:'+x['entityId'] for x in tabs if x['id']==t and x['contentType']=='agent-session'),None)

def quota():
    manifest=D/'profiles/desktop/node_modules/dsh-connect-credits/package.json'
    if not manifest.is_file() or json.loads(manifest.read_text(encoding='utf-8-sig')).get('name')!='dsh-connect-credits':
        return None
    s=json.loads((D/'dsh-connect-credits/snapshot.json').read_text(encoding='utf-8-sig'))
    if s.get('status')!='ready':return None
    groups=[]
    for g in s.get('groups',[]):
        accounts=[dict(balance=x.get('credits'),soon=x.get('expiringSoon'),limited=bool(x.get('limit')),current=bool(x.get('current'))) for x in g['accounts']]
        groups.append(dict(name=g['name'],accounts=accounts))
    return dict(at=s['at'],total=s['totals'].get('credits') if s['totals'].get('hasCredits') else None,soon=s['totals'].get('expiringSoon') if s['totals'].get('hasExpiring') else None,groups=groups,windows=[{k:x.get(k) for k in ('label','percent','resetText')} for x in (s.get('goQuota') or {}).get('windows',[])])

def read(f,clean):
    import dsh_bridge
    sid=f.stem
    if not dsh_bridge.valid_id(sid):return None
    st=f.stat()
    if sid in cache and cache[sid][0]==st.st_mtime_ns:return cache[sid][1]
    a=json.loads(f.read_text(encoding='utf-8-sig'))['record']
    def val(k):return (a['rows'].get(k) or {}).get('val') or {}
    ident=a['identity']
    cwd=ident.get('cwd','')
    tl=val('timeline')
    if not tl.get('hasTurn') and not val('sessionStats').get('turns'):return None
    stats=val('sessionStats')
    model=val('modelSelection').get('lastUsed') or {}
    sub=val('subagent').get('identity') or {}
    title=sub.get('label') or val('title') or '@untitled'
    boundary=val('turnBoundary')
    last=st.st_mtime_ns//1000000
    status='running' if boundary.get('openTurnStartSeq') is not None else 'completed' if boundary.get('lastTurn') else 'unknown'
    agent=val('agentTeam')
    tasks=[dict(title=clean(t.get('subject'))[:90],state=t.get('status','unknown'),owner=clean(t.get('ownerName'))[:40]) for t in agent.get('tasks',[])[:30]]

    child=[(x['childId'],x.get('label')) for x in (val('subagentCatalog').get('head') or {}).get('values',[]) if dsh_bridge.valid_id(x.get('childId'))]
    pressure=val('contextPressure')
    used=pressure.get('projectedTokens')
    if used is None:used=pressure.get('pressureTokens')
    ctx=dict(usedTokens=used,windowTokens=pressure.get('contextWindow'))
    boundary_parent=ident.get('parentSession')
    parent_raw=boundary_parent if isinstance(boundary_parent,str) and boundary_parent!=sid else None
    row=dict(effort=model.get('reasoningEffort'),context=ctx,id='dsh:'+sid,source='DSH',parent=None,parentRaw=parent_raw,project=Path(cwd).name,workspace=cwd,title=clean(title)[:90],model=' / '.join(str(model.get(k)) for k in ('provider','model') if model.get(k)),status=status,start=ident.get('createdAt') or last,last=last,count=tl.get('toolCount') or 0,logs=[],preview=val('turnOutline').get('draft'),detail='DSH',tasks=tasks,progress=progress_data(val,clean),turnCount=stats.get('turns') or 1,child=child,sub=bool(sub))
    row.update(turnStart=(tl.get('activity') or {}).get('open'), steps=stats.get('steps'), decodeTokens=stats.get('decodeTokens'),
               decodeMs=stats.get('decodeMs'), turnCount=stats.get('turns'),
               worktree=val('forgeWorktree').get('cwd') or cwd)
    cache[sid]=(st.st_mtime_ns,row)
    return row

def sessions(clean):
    import dsh_bridge
    base=D/'storages/session_projcache/sessions'
    ids={f.name for f in (D/'sessions').glob('*/*') if f.is_dir() and dsh_bridge.valid_id(f.name)}
    rows={};errors=0
    for sid in ids:
        f=base/(sid+'.json')
        if not f.is_file():continue
        try:
            x=read(f,clean)
            if x:rows[sid]=dict(x)
        except (ValueError,KeyError,TypeError,AttributeError,OSError):errors+=1
    for n in rows.values():
        for sid,label in n['child']:
            if sid in rows and rows[sid]!=n:
                rows[sid]['parent']=n['id']
                rows[sid]['parentRaw']=n['id'].split(':',1)[-1]
                if label:rows[sid]['title']=clean(label)[:90]
    return [n for n in rows.values() if not n['sub'] or n['parent']],errors
