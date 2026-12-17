import unittest
import collect_tree as tree


class IdentityTests(unittest.TestCase):
    def test_pending_only(self):
        for kind in ('question','approval'):
            for state in ('pending','resolved','cancelled'):
                turn=dict(status='running',start=1)
                tree.record_prompt(turn,dict(body=dict(kind=kind,resolution=dict(state=state),questions=[{},{}])))
                self.assertEqual('prompt' in turn,state=='pending')
                if state=='pending':
                    self.assertEqual(turn['prompt']['count'],2 if kind=='question' else 1)

    def test_native_ids_not_titles(self):
        for agent,prefix in [('opencode','OpenCode:'),('dsh','DSH:dsh:'),('codex','Codex:codex:'),
                             ('trae','Trae:trae:'),('qoder','Qoder:qoder:'),('qoder-cn','Qoder CN:qoder-cn:')]:
            owners=tree.provider_owners(dict(s=dict(provider=agent,providerHandleChain=[
                dict(handle=dict(nativeId='id',threadId='id'))])))
            def node(key,**kw):
                return dict(id=key,parent=None,title='same',**kw)
            parent=node('Orca:s',mirror=prefix+'id')
            native=node(prefix+'id',model='test',steps=4,tps=8)
            separate=node(prefix+'other')
            child=dict(id='child',parent=prefix+'id')
            result=tree.merge_providers(dict(nodes=[parent,native,separate,child]),owners)
            self.assertEqual(result['nodes'],[parent,separate,child])
            self.assertEqual(parent['tps'],8)
            self.assertEqual(child['parent'],parent['id'])
            self.assertEqual(tree.merge_providers(dict(nodes=[native,separate]),owners)['nodes'],[separate])

    def test_orca_engine_mirror_for_trae_and_qoder(self):
        import tempfile
        from pathlib import Path
        from unittest.mock import patch
        import dsh
        for provider,engine,key,prefix in [('trae','Trae','trae-1','trae:'),
                                           ('qoder','Qoder','qoder-1','qoder:'),
                                           ('qoder-cn','Qoder CN','qoder-cn-1','qoder-cn:')]:
            with tempfile.TemporaryDirectory() as tmp:
                with patch.object(tree,'codex_home',Path(tmp)), patch.object(dsh,'active',return_value=None), \
                        patch.object(dsh,'D',Path(tmp)):
                    native=dict(id=prefix+key,source=engine,parent=None,title='native',project='p',
                                workspace='/w/p',start=1,last=2,status='completed',model='native-model',
                                effort='high',detail='',logs=[],count=0,context=dict(usedTokens=10,windowTokens=100))
                    orca=dict(id='orca:'+key,source='Orca',parent=None,title='orca',project='p',workspace='/w/p',
                              start=1,last=2,status='completed',model='',effort=None,detail='',logs=[],count=0,
                              provider=provider,nativeId=key,turnCount=1)
                    data=tree.sessions_tree([orca,native],[])
                    node=next(n for n in data['nodes'] if n['id']=='Orca:orca:'+key)
                    self.assertEqual(node['engine'],engine)
                    self.assertEqual(node['mirror'],engine+':'+prefix+key)
                    owners=tree.provider_owners(dict(s=dict(provider=provider,providerHandleChain=[
                        dict(handle=dict(nativeId=key))])))
                    merged=tree.merge_providers(data,owners)
                    self.assertEqual([n['id'] for n in merged['nodes']],['Orca:orca:'+key])
                    merged_node=merged['nodes'][0]
                    self.assertEqual(merged_node['model'],'native-model')
                    self.assertEqual(merged_node['effort'],'high')
                    self.assertEqual(merged_node['context'],{'used':10,'window':100})
                    self.assertNotIn('mirror',merged_node)
