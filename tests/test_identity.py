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
        for agent,prefix in [('opencode','OpenCode:'),('dsh','DSH:dsh:'),('codex','Codex:codex:')]:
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
