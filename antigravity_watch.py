import json
import sqlite3
from contextlib import closing
from pathlib import Path


def messages(row):
    parts=[]
    for role,body,offsets in [('user',row[0],row[1]),('assistant',row[2],row[3])]:
        if not body or not offsets:continue
        data=body.encode('utf8')
        marks=json.loads(offsets)
        for i,(step,start) in enumerate(marks):
            end=marks[i+1][1] if i+1<len(marks) else len(data)
            text=data[start:end].decode('utf8').strip()
            if text:parts.append((step,role,text[:1500]))
    return [(role,text) for _,role,text in sorted(parts)[-8:]]



def collect():
    index=Path.home()/'.gemini'/'antigravity'/'conversation_summaries.db'
    if not index.is_file():return []
    with closing(sqlite3.connect(index.as_uri()+'?mode=ro',uri=True,timeout=.2)) as db:
        rows=db.execute('''SELECT conversation_id,title,project,workspace,last_modified_time,step_count
            FROM conversations_fts WHERE chunk_index=-1 AND archived=0
            ORDER BY last_modified_time DESC LIMIT 100''').fetchall()
        history={}
        for sid,*_ in rows[:12]:
            row=db.execute("""SELECT user_body,user_step_byte_offsets,agent_body,agent_step_byte_offsets
                FROM conversations_fts WHERE conversation_id=? AND chunk_index>=0
                ORDER BY chunk_index DESC LIMIT 1""",(sid,)).fetchone()
            if row:
                try:history[sid]=messages(row)
                except (ValueError,TypeError,IndexError,KeyError,AttributeError):pass
    result=[]
    for sid,title,project,workspace,stamp,count in rows:
        if not isinstance(sid,str) or not sid or not isinstance(stamp,int):continue
        if any(x is not None and not isinstance(x,str) for x in (title,project,workspace)):continue
        # Summary timestamps are Unix nanoseconds. No live execution state is exposed.
        last=stamp//1000000
        result.append(dict(id='agy:'+sid,source='Antigravity',parent=None,
            title=title or '@untitled',project=project or '@workspace',workspace=workspace or '',
            start=last,last=last,status='unknown',nativeUnread=False,model='',detail='',logs=[],count=0,messages=history.get(sid,[])))
    return result
