import unittest
from activity import record_worker_tool, record_thinking, operation_label

class WorkerActivityTests(unittest.TestCase):
    def test_current_turn_not_limited_to_display_log(self):
        turn={}
        for i,name in enumerate(['pwsh']*49+['read']*10+['grep']):
            record_worker_tool(turn,dict(name=name,state='failed' if i<3 else 'completed',
                input={'command':'cd private; Select-String -Pattern private'}))
        self.assertEqual(turn['workerActivity'],dict(tools=49,reads=10,searches=1,failed=3,
            latest='pwsh cd private; Select-String -Pattern private'))

    def test_excerpt_keeps_useful_redacted_context(self):
        self.assertEqual(operation_label('pwsh',{'command':
            "$p='panel.js'; Select-String -Path $p -Pattern 'tool' | ForEach-Object { $_.Line }"}),
            "pwsh $p='panel.js'; Select-String -Path $p -Pattern 'tool' | ForEach-Object { $_.Line }")
        long=operation_label('shell',{'command':'grep -n '+('needle '*60)+'panel.js'})
        self.assertLessEqual(len(long),250)
        self.assertTrue(long.endswith(' …'))
        self.assertNotIn('secret',operation_label('pwsh',{'command':'git show --token=secret'}))

    def test_thinking_count_combines_with_tool_stats(self):
        turn={}
        record_thinking(turn,12)
        self.assertEqual(turn['workerActivity']['thinking'],12)
        record_worker_tool(turn,dict(name='pwsh',state='completed',input={'command':'git status'}))
        self.assertEqual(turn['workerActivity']['thinking'],12)
        self.assertEqual(turn['workerActivity']['tools'],1)
        record_thinking(turn,0)
        self.assertEqual(turn['workerActivity']['thinking'],12)

    def test_no_arguments_or_secret_files(self):
        self.assertEqual(operation_label('pwsh',{'command':'git show --token=private'}),'pwsh')
        self.assertEqual(operation_label('read',{'path':'/private/.env'}),'read')
        self.assertEqual(operation_label('read',{'path':'/private/panel.js'}),'read panel.js')
        self.assertEqual(operation_label('grep',{'pattern':'sensitive'}),'grep')
