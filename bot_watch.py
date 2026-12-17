"""Resolve local Orca bot identities without exporting bot configuration."""
import base64
import json
import os
import re
import sqlite3
from contextlib import closing
from pathlib import Path


def avatar(bot):
    value = bot.get('avatar') or ''
    mascot = re.fullmatch(r'mascot:([A-Z][0-9]{1,2})', value)
    home = Path.home()
    try:
        if mascot:
            resources = Path(os.environ.get('LOCALAPPDATA', home))/'Programs/orca/resources'
            roots = [resources, Path('/Applications/Orca.app/Contents/Resources'), Path('/opt/Orca/resources')]
            for base in roots:
                folder = base/'app.asar.unpacked/out/renderer/assets'
                if not folder.is_dir():
                    continue
                for path in folder.glob(mascot[1]+'-????????.webp'):
                    if path.is_file() and path.stat().st_size < 65536:
                        raw = path.read_bytes()
                        if raw[:4] == b'RIFF' and raw[8:12] == b'WEBP':
                            return 'data:image/webp;base64,'+base64.b64encode(raw).decode()
        elif value.startswith('upload:'):
            folder = Path(bot.get('folder') or '')
            base = home/'.orca/bots'
            if folder.is_absolute() and not str(folder).startswith(('//',chr(92)*2)) and folder.parent == base:
                path = folder/'avatar.png'
                if path.resolve().parent.parent == base and path.is_file() and path.stat().st_size <= 131072:
                    raw = path.read_bytes()
                    if raw.startswith(b'\x89PNG\r\n\x1a\n'):
                        return 'data:image/png;base64,'+base64.b64encode(raw).decode()
    except (OSError, ValueError, RuntimeError):
        pass
    return ''


def attach(rows, base):
    path = base/'profiles/local-default/profile-state.db'
    try:
        with closing(sqlite3.connect(path.as_uri()+'?mode=ro', uri=True, timeout=.15)) as db:
            docs = {k: json.loads(v) for k,v in db.execute(
                "select domain,payload from profile_state_documents where domain in ('bots','projects','projectHostSetups')")}
            meta = {json.loads(k)[0]:json.loads(v) for k,v in db.execute(
                "select part_key,payload from profile_state_document_parts where domain='worktreeMeta'")}
        link(rows, docs)
        projects = {p['id']:p.get('displayName') for p in docs.get('projects', [])}
        for r in rows:
            if r['source'] != 'Orca':
                continue
            w = r.get('workspace','')
            info = meta.get(w,{})
            pid = info.get('projectId')
            if r.get('bot'):
                r['spaceName'] = r['bot']['name']
            elif pid in projects:
                r['project'] = '@workspace' if projects[pid]=='~' else projects[pid] or r['project']
                r['spaceName'] = info.get('displayName')
            r['spaceKey'] = w
    except (OSError, sqlite3.Error, ValueError, TypeError, AttributeError, KeyError):
        # Older profile formats must not prevent normal chat collection.
        return


def link(rows, docs):
    bots = docs.get('bots') or []
    if not bots:
        return
    projects = {p['id']:p.get('displayName') for p in docs.get('projects', [])}
    chats = {b['chatSessionId']:b for b in bots if b.get('chatSessionId')}
    folders = {}
    for b in bots:
        if b.get('folderWorkspaceId'):
            key = 'folder:'+b['folderWorkspaceId']
            folders[key] = None if key in folders else b
    images = {}
    for row in rows:
        if row['source'] != 'Orca':
            continue
        bot = chats.get(row.get('sid')) or folders.get(row.get('workspace'))
        if not bot or not bot.get('name'):
            continue
        key = bot['id']
        if key not in images:
            images[key] = avatar(bot)
        row['bot'] = dict(owner=key,name=bot['name'][:60], image=images[key])
        pid = bot.get('projectId')
        project = projects.get(pid)
        paths = {s['path'] for s in docs.get('projectHostSetups', [])
                 if pid and s.get('projectId') == pid and s.get('hostId') == bot.get('hostId') and s.get('path')}
        if len(paths) == 1:
            path = paths.pop().replace(chr(92),'/').rstrip('/')
            row['botGroup'] = path
            row['project'] = path.split('/')[-1] or project or '@bots'
        else:
            row['project'] = project or '@bots'
            row['botGroup'] = 'bot-project:'+pid if project else '@bots'

def items(data, base, clean):
    chats = {}
    images = {}
    budget = 200000
    for node in data['nodes']:
        if not node.get('bot'):
            continue
        bot = node['bot']
        key = bot.pop('owner')
        image = bot.pop('image')
        if image and image not in images and len(image) <= budget:
            images[image] = len(images)
            budget -= len(image)
        if image in images:
            bot['index'] = images[image]
        chats[key, node['id'].removeprefix('Orca:')] = node
    if not chats:
        return data
    data['botImages'] = list(images)
    try:
        with closing(sqlite3.connect((base/'bot-items.sqlite').as_uri()+'?mode=ro', uri=True, timeout=.15)) as db:
            for (owner, chat), node in chats.items():
                rows = []
                overflow = {}
                for number,title,status,updated in db.execute("""
                    SELECT number,title,status,updated_at FROM items
                    WHERE owner_bot_id=? AND chat_id=?
                    ORDER BY status='needs_you' DESC,status IN ('done','canceled'),number DESC
                """, (owner,chat)):
                    state = {'done':'completed','working':'running','planned':'pending',
                             'needs_you':'attention','waiting':'waiting','canceled':'cancelled'}.get(status,'unknown')
                    if state in ('attention','running','waiting'):
                        node['botLive'] = state if state == 'running' else node.get('botLive',state)
                    if len(rows) >= 100:
                        overflow[state] = overflow.get(state,0)+1
                        continue
                    text = '#'+str(number)+' '+clean(title)[:140]
                    rows.append(dict(title=text,state=state,level=0,group=False,number=number))
                    if state == 'attention' and 'botAsk' not in node:
                        node['botAsk'] = dict(kind='attention',name=text,time=updated)
                for state,count in overflow.items():
                    rows.append(dict(title='… +'+str(count),state=state,level=0,group=False,weight=count))
                if rows:
                    tree = dict(id='bot-items',title=node['bot']['name'],rows=rows)
                    node['progress'].setdefault('trees',[]).insert(0,tree)
    except sqlite3.Error:
        pass
    return data
