"""Adapt DSH projections to the ordering and counts in Pocket live.mjs."""
def tasks_in_order(tasks,clean):
    rows=[t for t in tasks if isinstance(t,dict) and t.get('status')!='retired']
    ids={t.get('id') for t in rows if t.get('id')}
    children={}
    for t in rows:
        p=t.get('parent')
        children.setdefault(p if p in ids else None,[]).append(t)
    out=[];seen=set()
    def walk(t,level):
        if id(t) in seen:return
        seen.add(id(t))
        kids=children.get(t['id'],[]) if t.get('id') else []
        state={'done':'completed','completed':'completed','active':'running','in_progress':'running','blocked':'blocked'}.get(t.get('status'),'pending')
        steps=t.get('done')
        pct=0
        if isinstance(steps,list) and len(steps)>=2 and all(isinstance(z,(int,float)) for z in steps[:2]) and steps[1]>0:
            pct=max(0,min(1,steps[0]/steps[1]))
        out.append(dict(title=clean(t.get('title') or t.get('content'))[:140],level=level,group=bool(kids),state=state,progress=1 if state=='completed' else pct,note=clean(t.get('note'))[:130]))
        for child in kids:walk(child,level+1)
    for t in children.get(None,[]):walk(t,0)
    return out

def project(val,clean):
    current=val('goal').get('current') or {}
    g=current.get('goal') or {}
    goal=None
    if g.get('objective'):
        goal=dict(title=clean(g['objective']),state=g.get('phase'),rounds=current.get('roundsStarted',0),limit=g.get('maxGoalRounds') or 0,reason=clean(g.get('blockedReason')))
    view=val('timeline').get('view') or {}
    trees=[]
    todo=val('todos')
    if isinstance(todo,list) and todo:
        trees.append(dict(id='todo',title='@tree',rows=tasks_in_order(todo,clean)))
    for tr in sorted(view.get('trees') or [],key=lambda x:x.get('id')!=view.get('activeTreeId')):
        rows=tasks_in_order(tr.get('tasks') or [],clean)
        if rows:trees.append(dict(id=tr.get('id'),title=clean(tr.get('title'))[:120],rows=rows))
    tokens=val('tokenUsage').get('totals') or {}
    return dict(goal=goal,trees=trees,tokens=sum(tokens.get(k) or 0 for k in ('uncachedInputTokens','outputTokens','cacheReadTokens','cacheWriteTokens')) if tokens else None)
