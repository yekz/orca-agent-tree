"""Executable adapter contract. All session records are fictional."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import collect_tree as tree
import dsh
import progress

ROOT = Path(__file__).resolve().parents[1]


def sample(turn, session, parent=None, state="completed"):
    return dict(id=f"demo:{turn}", sid=session, source="Demo", parent=parent,
                title="Example", project="atlas", workspace="/demo/atlas",
                start=turn, last=tree.now(), status=state, model="test-model",
                effort="high", detail="", count=0, logs=[],
                context=dict(usedTokens=40, windowTokens=100))


class AdapterTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        for p in (patch.object(tree, "codex_home", Path(tmp.name)),
                  patch.object(dsh, "active", return_value=None),
                  patch.object(dsh, "D", Path(tmp.name))):
            p.start()
            self.addCleanup(p.stop)

    def test_group_and_link(self):
        data = tree.sessions_tree([sample(1, "root"), sample(2, "root", state="running"),
                                   sample(3, "child", "demo:1")], [])
        self.assertIsNone(data["credits"])
        nodes = {n["id"]: n for n in data["nodes"]}
        self.assertEqual(len(nodes), 2)
        root = nodes["Demo:root"]
        self.assertEqual(root["total"], 2)
        self.assertEqual(root["status"], "running")
        self.assertEqual(root["effort"], "high")
        self.assertEqual(root["context"], {"used": 40, "window": 100})
        self.assertEqual(nodes["Demo:child"]["parent"], root["id"])

    def test_missing_and_cyclic_parents(self):
        rows = [sample(1, "a", "demo:2"), sample(2, "b", "demo:1"), sample(3, "c", "absent")]
        result = tree.sessions_tree(rows, [])["nodes"]
        self.assertEqual(sum(not n["parent"] for n in result), 2)

    def test_unavailable_adapter(self):
        with patch.object(tree, "ADAPTERS", ("missing_test_module",)), patch.object(
                tree, "orca", return_value=({"demo:1": sample(1, "root")}, [], {}, {})):
            data = tree.tree()
        self.assertEqual(len(data["nodes"]), 1)
        self.assertEqual(len(data["warnings"]), 1)

    def test_native_dispatch_and_closed_tabs(self):
        chats=[dict(sample(i,str(i)),source='Orca',dispatchParent=str(i-1)) for i in (1,2,3)]
        child=sample(4,'native','demo:1')
        parts={('unifiedTabs',i):[dict(contentType='agent-session',entityId=str(i))] for i in (2,3)}
        data=tree.sessions_tree(chats+[child,sample(5,'external')],[])
        nodes={n['id']:n for n in data['nodes']}
        self.assertEqual(nodes['Orca:2']['parent'],'Orca:1')
        tree.filter_closed(data,tree.open_chats(parts))
        self.assertEqual({n['id'] for n in data['nodes']},{'Orca:2','Orca:3','Demo:external'})
        self.assertIsNone(nodes['Orca:2']['parent'])
        self.assertEqual(nodes['Orca:3']['parent'],'Orca:2')
        tree.filter_closed(data,set())
        self.assertEqual([n['id'] for n in data['nodes']],['Demo:external'])

    def test_quiet_open_chat(self):
        import sqlite3
        db=sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.execute('create table journal_items(session_id,item_id,payload_json,kind,hidden)')
        db.executemany("insert into journal_items values(?,?,null,'turn',0)",
                       [('quiet',0)]+[('busy',i) for i in range(121)])
        self.assertEqual(len(tree.recent_turns(db,{'quiet','busy'})),121)

    def test_stream_scoped_to_current_session_and_turn(self):
        import sqlite3
        db=sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.execute('create table journal_items(session_id,turn_item_id,epoch,ordinal,hidden,message_role,payload_json,item_id default 1)')
        def payload(text):
            return json.dumps(dict(body=dict(blocks=[dict(type='text',text=text)])))
        for i,(sid,turn,text) in enumerate([('demo','a','Agent Tree v1'),('demo','b','other turn'),('other','a','other session')]):
            db.execute("insert into journal_items values(?,?,0,?,0,'assistant',?,1)",(sid,turn,i,payload(text)))
        target={'Orca:demo':'a'}
        self.assertEqual(tree.live_previews(db,target)['Orca:demo'],'Agent Tree v1')
        reply='**Agent Tree v1.0.4**\n- streaming\n- finished'
        db.execute("update journal_items set payload_json=? where ordinal=0",(payload(reply),))
        self.assertEqual(tree.live_previews(db,target)['Orca:demo'],reply)
        result=tree.sessions_tree([dict(sample(1,'demo'),source='Orca',preview=reply)],[])
        self.assertEqual(result['nodes'][0]['preview'],reply)

    def test_live_reply_and_prior_messages(self):
        import sqlite3
        from unittest.mock import Mock
        db=sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.execute('create table journal_items(session_id,turn_item_id,epoch,ordinal,hidden,message_role,payload_json,item_id)')
        db.execute('create table journal_text_tail(session_id,epoch,item_id,seq,text)')
        for i,text in enumerate(['Earlier','**刚']):
            row=json.dumps(dict(revision=1,observedAt=tree.now(),body=dict(blocks=[dict(type='text',text=text)])))
            db.execute("insert into journal_items values('demo','a',0,?,0,'assistant',?,?)",(i,row,i))
        db.execute("insert into journal_text_tail values('demo',0,1,2,'才')")
        pool=Mock()
        future=pool.submit.return_value
        future.done.return_value=True
        future.result.return_value='**刚才** 已修复'
        streams=tree.Streams(pool)
        def read():return tree.live_previews(db,{'Orca:demo':'a'},streams)['Orca:demo']
        self.assertEqual(read(),'Earlier\n\n---\n\n**刚才')
        self.assertEqual(read(),'Earlier\n\n---\n\n**刚才** 已修复')
        db.execute("update journal_items set payload_json=json_set(payload_json,'$.revision',3,'$.body.blocks[0].text','final') where item_id=1")
        self.assertEqual(read(),'Earlier\n\n---\n\nfinal')
        self.assertFalse(streams.entries)

    def test_new_turn_starts_with_empty_preview(self):
        old=dict(sample(1,'chat'),source='Orca',preview='Earlier turn')
        new=dict(sample(2,'chat',state='running'),source='Orca')
        for state in ('running','completed'):
            new['status']=state
            node=tree.sessions_tree([old,new],[])['nodes'][0]
            self.assertEqual(node['preview'],'')
        new['preview']='Current turn only'
        node=tree.sessions_tree([old,new],[])['nodes'][0]
        self.assertEqual(node['preview'],'Current turn only')

    def test_preview_redacts_before_clipping(self):
        text='start\n'+'long '*1200+'\npassword: dont-show\n[docs](https://example.org)\nend'
        preview=tree.excerpt({'preview':text})
        self.assertTrue(preview.endswith('docs\nend'))
        self.assertLessEqual(len(preview),4096)
        self.assertNotIn('dont-show',preview)
        self.assertNotIn('example.org',preview)

    def test_progress(self):
        rows = progress.tasks_in_order([dict(id="a", title="Build"),
            dict(parent="a", title="Test", status="active", done=[2, 4])], tree.clean)
        self.assertTrue(rows[0]["group"])
        self.assertEqual((rows[1]["level"], rows[1]["progress"]), (1, 0.5))

    def test_dsh_effort_and_missing_metadata(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder)/"sample.json"
            rows = {"timeline": {"val": {"hasTurn": True}},
                    "modelSelection": {"val": {"lastUsed": {
                        "model": "demo", "reasoningEffort": "high"}}}}
            p.write_text(json.dumps({"record": {"identity": {}, "rows": rows}}))
            record = dsh.read(p, tree.clean)
            self.assertEqual(record["effort"], "high")
            self.assertEqual(record["model"], "demo")
            self.assertEqual(record["status"], "unknown")
            dsh.cache.clear()

    def test_session_metrics(self):
        rows = [dict(source="OpenCode", steps=2, decodeTokens=80, decodeMs=1000),
                dict(source="OpenCode", steps=1, decodeTokens=20, decodeMs=3000)]
        self.assertEqual(tree.metrics(rows, {}), dict(steps=3, turns=2, tps=25))
        self.assertEqual(tree.metrics([dict(source="Codex", count=18, decodeMs=0)], {}), {})

    def test_worktree_branch(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            gitdir = root/".git"/"worktrees"/"demo"
            gitdir.mkdir(parents=True)
            worktree = root/"demo"
            worktree.mkdir()
            marker = worktree/".git"
            marker.write_text("gitdir: "+str(gitdir), encoding="utf8")
            (gitdir/"gitdir").write_text(str(marker), encoding="utf8")
            (gitdir/"HEAD").write_text("ref: refs/heads/feature/demo\n")
            self.assertEqual(tree.branch_at(worktree), "feature/demo")
            (gitdir/"HEAD").write_text("a"*40)
            self.assertIsNone(tree.branch_at(worktree))

    def test_orca_dsh(self):
        self.assertEqual(tree.selected_model({"options":{"model":'["trae","deepseek-v4.1-flash"]'}}),
                         "trae / deepseek-v4.1-flash")
        context=tree.orca_context({"contextUsage":{"used":{"kind":"estimate","usage":{
            "inputTokens":100,"cacheReadInputTokens":20}},"window":{"tokens":500}}})
        self.assertEqual(context,dict(usedTokens=120,windowTokens=500,estimated=True))

    def test_commands(self):
        from activity import command_text,tool_command
        self.assertEqual(tool_command(dict(arguments='{"cmd":"git status --short"}')), "git status --short")
        self.assertNotIn("sensitive",command_text("curl --token sensitive"))
        self.assertNotIn("sensitive",command_text("git status\nsensitive"))

    def test_external_links(self):
        import navigation
        node=dict(source="OpenCode",harness="OpenCode",id="OpenCode:ses_demo")
        self.assertEqual(navigation.external(node),"opencode://session/ses_demo")
        self.assertIsNone(navigation.external(dict(node,id="OpenCode:ses_demo?x=1")))
        self.assertIsNone(navigation.external(dict(node,harness="Orca",source="Orca")))
        sid="766089f1-d262-4a51-abbb-d1d1461ea71d"
        self.assertEqual(navigation.external(dict(source="Qoder",id="Qoder:qoder:"+sid)),
                         "qoder://chat/open?sessionId="+sid)
        self.assertEqual(navigation.external(dict(source="Qoder CN",id="Qoder CN:qoder-cn:"+sid)),
                         "qoder-cn://chat/open?sessionId="+sid)
        self.assertIsNone(navigation.external(dict(source="Qoder CN",id="Qoder CN:qoder-cn:not-a-uuid")))
        self.assertIsNone(navigation.external(dict(source="Trae",id="Trae:trae:"+sid)))

    def test_qoder_links_need_registered_scheme_and_trae_needs_cli(self):
        import navigation
        sid="766089f1-d262-4a51-abbb-d1d1461ea71d"
        nodes=[dict(source="Qoder",id="Qoder:qoder:"+sid),
               dict(source="Qoder CN",id="Qoder CN:qoder-cn:"+sid),
               dict(source="Trae",id="Trae:trae:"+sid)]
        with patch.object(navigation,"registered",return_value=False), \
             patch.object(navigation,"trae_cli",return_value=None):
            navigation.annotate(nodes)
        self.assertEqual([n.get("canOpen") for n in nodes],[None,None,None])
        with patch.object(navigation,"registered",return_value=True), \
             patch.object(navigation,"trae_cli",return_value=None):
            navigation.annotate(nodes)
        self.assertTrue(nodes[0].get("canOpen"))
        self.assertTrue(nodes[1].get("canOpen"))
        self.assertIsNone(nodes[2].get("canOpen"))
        with patch.object(navigation,"trae_cli",return_value=Path(__file__)):
            navigation.annotate(nodes)
        self.assertTrue(nodes[2].get("canOpen"))

    def test_launch_cleans_inherited_electron_switch(self):
        import navigation
        sid="766089f1-d262-4a51-abbb-d1d1461ea71d"
        with patch.dict("os.environ",{"ELECTRON_RUN_AS_NODE":"1","BUN_BE_BUN":"1"}):
            env=navigation.clean_env()
        self.assertNotIn("ELECTRON_RUN_AS_NODE",env)
        self.assertNotIn("BUN_BE_BUN",env)
        with patch.dict("os.environ",{"ELECTRON_RUN_AS_NODE":"1"}), \
             patch.object(navigation.subprocess,"Popen") as spawn, \
             patch.object(navigation.os,"name","nt"):
            self.assertTrue(navigation.launch_external("qoder-cn://chat/open?sessionId="+sid))
        self.assertNotIn("ELECTRON_RUN_AS_NODE",spawn.call_args.kwargs["env"])
        self.assertEqual(spawn.call_args.args[0][-1],"qoder-cn://chat/open?sessionId="+sid)

    def test_trae_launch_resumes_in_new_console(self):
        import navigation
        node=dict(source="Trae",id="Trae:trae:019fbcca-0000-7000-8000-00000000trae",
                  workspace="/demo/atlas")
        with patch.object(navigation,"trae_cli",return_value=Path("traecli.cmd")), \
             patch.object(navigation.os.path,"isdir",return_value=False), \
             patch.object(navigation.subprocess,"Popen") as spawn:
            self.assertTrue(navigation.open_trae(node))
        args=spawn.call_args.args[0]
        self.assertIn("resume",args)
        self.assertIn("019fbcca-0000-7000-8000-00000000trae",args)
        self.assertIsNone(spawn.call_args.kwargs["cwd"])
        with patch.object(navigation,"trae_cli",return_value=None), \
             patch.object(navigation.subprocess,"Popen") as spawn:
            self.assertFalse(navigation.open_trae(node))
            spawn.assert_not_called()

    def test_languages(self):
        languages = json.loads((ROOT/"languages.js").read_text(encoding="utf8").split("=", 1)[1])
        self.assertEqual(set(languages), set("zh en ja ko ar bn de es fr hi id pt ru tr ur".split()))
        for code, messages in languages.items():
            self.assertEqual(messages.keys(), languages["en"].keys())
            self.assertTrue(all(messages.values()))
            filename = "README.md" if code == "en" else f"README.{code}.md"
            self.assertTrue((ROOT/filename).is_file())
