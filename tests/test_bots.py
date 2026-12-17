import sqlite3
import tempfile
import unittest
from pathlib import Path
import bot_watch


class BotTests(unittest.TestCase):
    def test_identity_and_projects(self):
        bots = [dict(id="b",name="Helper",chatSessionId="s",folderWorkspaceId="f",
                     hostId="local",projectId="p",avatar="mascot:../bad"),
                dict(id="u",name="Solo",chatSessionId="solo")]
        docs = dict(bots=bots,projects=[dict(id="p",displayName="Garden")],
                    projectHostSetups=[dict(projectId="p",hostId="local",path="D:/garden")])
        rows = [dict(source="Orca",sid=sid,workspace=ws) for sid,ws in
                [("s","home"),("other","folder:f"),("solo","home"),("normal","home")]]
        bot_watch.link(rows,docs)
        self.assertEqual(rows[0]["botGroup"],"D:/garden")
        self.assertEqual(rows[1]["bot"]["name"],"Helper")
        self.assertEqual(rows[2]["project"],"@bots")
        self.assertNotIn("bot",rows[3])

    def test_task_scope_and_states(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp)
            db=sqlite3.connect(base/"bot-items.sqlite")
            db.execute("create table items(owner_bot_id,chat_id,number,title,status,updated_at)")
            db.executemany("insert into items values(?,?,?,'test',?,1)",
                [("b","s",i,state) for i,state in enumerate(["planned","working","waiting","needs_you","done","canceled"])] +
                [("other","s",9,"done"),("b","other",10,"done")])
            db.commit()
            db.close()
            n=dict(id="Orca:s",bot=dict(owner="b",name="Helper",image=""),progress={})
            bot_watch.items(dict(nodes=[n]),base,str)
            self.assertEqual(n["botAsk"]["name"],"#3 test")
            self.assertCountEqual([r["state"] for r in n["progress"]["trees"][0]["rows"]],
                                  ["pending","running","waiting","attention","completed","cancelled"])
            self.assertCountEqual([r["number"] for r in n["progress"]["trees"][0]["rows"]], range(6))
