import unittest
from progress import steps_progress


class StepsProgressTests(unittest.TestCase):
    def test_update_steps_projection(self):
        proj = steps_progress({
            'name': 'update_steps',
            'input': {
                'steps': [
                    {'title': 'Read schema', 'status': 'done'},
                    {'title': 'Run export', 'status': 'in_progress'},
                    {'title': 'Skip old check', 'status': 'skipped'},
                    {'title': 'Broken gate', 'status': 'failed'},
                    {'title': 'Send report', 'status': 'pending'},
                ]
            },
        }, lambda s: str(s or '').strip())
        self.assertIsNotNone(proj)
        self.assertEqual(len(proj['trees']), 1)
        tree = proj['trees'][0]
        self.assertEqual(tree['id'], 'steps')
        self.assertEqual(tree['title'], '@tree')
        self.assertEqual(
            [(r['title'], r['state'], r['progress']) for r in tree['rows']],
            [
                ('Read schema', 'completed', 1),
                ('Run export', 'running', 0),
                ('Skip old check', 'cancelled', 0),
                ('Broken gate', 'blocked', 0),
                ('Send report', 'pending', 0),
            ],
        )

    def test_todo_write_projection(self):
        proj = steps_progress({
            'name': 'todo_write',
            'input': {
                'todos': [
                    {'content': 'Inspect branch', 'status': 'completed'},
                    {'content': 'Apply patch', 'status': 'in_progress'},
                ]
            },
        }, lambda s: str(s or '').strip())
        self.assertIsNotNone(proj)
        self.assertEqual(proj['trees'][0]['id'], 'todo')
        self.assertEqual(
            [(r['title'], r['state']) for r in proj['trees'][0]['rows']],
            [('Inspect branch', 'completed'), ('Apply patch', 'running')],
        )

    def test_ignores_other_tools_and_empty_inputs(self):
        self.assertIsNone(steps_progress({'name': 'read_file', 'input': {'steps': [{'title': 'x', 'status': 'pending'}]}}, lambda s: s))
        self.assertIsNone(steps_progress({'name': 'update_steps', 'input': {'steps': []}}, lambda s: s))
        self.assertIsNone(steps_progress({'name': 'update_steps', 'input': {}}, lambda s: s))


if __name__ == '__main__':
    unittest.main()
