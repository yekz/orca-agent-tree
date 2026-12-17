import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import antigravity_watch as ag

class DesktopTests(unittest.TestCase):
    def test_roles(self):
        self.assertEqual(ag.messages(('你好\n追问','[[0,0],[2,7]]','a\nb','[[1,0],[3,2]]')),
                         [('user','你好'),('assistant','a'),('user','追问'),('assistant','b')])

    def test_discovery(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(Path,'home',return_value=Path(folder)):
            self.assertEqual(ag.collect(),[])
            index=Path(folder)/'.gemini/antigravity/conversation_summaries.db'
            index.parent.mkdir(parents=True)
            db=sqlite3.connect(index)
            db.execute('create table conversations_fts(conversation_id,title,project,workspace,last_modified_time,step_count,chunk_index,archived,user_body,user_step_byte_offsets,agent_body,agent_step_byte_offsets)')
            self.assertEqual(ag.collect(),[])
            for sid,stamp,arch in [('a',2000000,0),('b',1000000,0),('c',3,1),('bad','x',0)]:
                db.execute("insert into conversations_fts values(?,'same','','',?,4,-1,?,null,null,null,null)",(sid,stamp,arch))
            db.commit()
            db.close()
            self.assertEqual([(r['id'],r['last']) for r in ag.collect()],[('agy:a',2),('agy:b',1)])
