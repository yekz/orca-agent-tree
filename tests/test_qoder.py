import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import qoder_watch as qoder


def write_session(path, records):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', encoding='utf8', newline='\n') as stream:
        for record in records:
            stream.write((record if isinstance(record, str) else json.dumps(record, ensure_ascii=False)) + '\n')


class QoderTests(unittest.TestCase):
    def setUp(self):
        qoder._CACHE.clear()
        qoder._LABELS.clear()
        qoder._META.clear()

    def tearDown(self):
        qoder._CACHE.clear()

    def test_missing_store(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(Path, 'home', return_value=Path(folder)), \
                patch.dict(os.environ, {'QODER_CONFIG_DIR': '', 'QODERCN_CONFIG_DIR': ''}):
            self.assertEqual(qoder.collect(), [])

    def test_transcript_and_tool_results(self):
        sid = '766089f1-d262-4a51-abbb-d1d1461ea71d'
        with tempfile.TemporaryDirectory() as folder, patch.object(Path, 'home', return_value=Path(folder)), \
                patch.dict(os.environ, {'QODER_CONFIG_DIR': '', 'QODERCN_CONFIG_DIR': ''}):
            root = Path(folder) / '.qoder' / 'projects'
            write_session(root / 'E--work-alpha' / (sid + '.jsonl'), [
                {'type': 'workspace-directories', 'sessionId': sid, 'directories': ['E:\\work\\alpha']},
                {'type': 'runtime-config', 'sessionId': sid, 'model': 'cfg-model', 'reasoningEffort': 'high',
                 'contextWindow': None, 'timestamp': 1793006708393},
                'not json',
                {'type': 'attachment', 'attachment': {'content': 'ignored'}, 'sessionId': sid},
                {'type': 'user', 'uuid': 'u1', 'timestamp': '2026-10-26T09:25:08.731Z',
                 'message': {'role': 'user', 'content': [{'type': 'text', 'text': 'first prompt'}]},
                 'origin': {'kind': 'human'}, 'cwd': 'E:\\work\\alpha', 'sessionId': sid},
                {'type': 'assistant', 'uuid': 'a1', 'timestamp': '2026-10-26T09:25:09.000Z',
                 'message': {'id': 'm1', 'role': 'assistant', 'model': 'real-model', 'stop_reason': None,
                             'content': [{'type': 'thinking', 'thinking': 'hidden'},
                                         {'type': 'text', 'text': 'answer one'}]}},
                {'type': 'assistant', 'uuid': 'a2', 'timestamp': '2026-10-26T09:25:09.100Z',
                 'message': {'id': 'm1', 'role': 'assistant', 'model': 'real-model', 'stop_reason': 'tool_use',
                             'content': [{'type': 'tool_use', 'id': 't1', 'name': 'Bash',
                                          'input': {'command': 'git status --short'}}]}},
                {'type': 'user', 'uuid': 'u2', 'timestamp': '2026-10-26T09:25:10.000Z',
                 'message': {'role': 'user', 'content': [{'type': 'tool_result', 'tool_use_id': 't1', 'content': 'ok'}]}},
                {'type': 'user', 'uuid': 'u3', 'timestamp': '2026-10-26T09:25:11.000Z',
                 'message': {'role': 'user', 'content': [{'type': 'text', 'text': 'second prompt'}]},
                 'origin': {'kind': 'human'}},
                {'type': 'assistant', 'uuid': 'a3', 'timestamp': '2026-10-26T09:25:12.000Z',
                 'message': {'id': 'm2', 'role': 'assistant', 'model': 'real-model', 'stop_reason': 'end_turn',
                             'content': [{'type': 'text', 'text': 'final answer'}]}},
            ])
            rows = qoder.collect()
            self.assertEqual(len(rows), 1)
            row = rows[0]
            self.assertEqual(row['id'], 'qoder:' + sid)
            self.assertEqual(row['source'], 'Qoder')
            self.assertEqual(row['title'], 'first prompt')
            self.assertEqual(row['project'], 'alpha')
            self.assertEqual(row['workspace'], 'E:\\work\\alpha')
            self.assertEqual(row['model'], 'real-model')
            self.assertEqual(row['effort'], 'high')
            self.assertEqual(row['status'], 'completed')
            self.assertEqual(row['count'], 1)
            self.assertEqual(row['turnCount'], 2)
            self.assertEqual(row['start'], 1793006708393)
            self.assertEqual(row['last'], qoder._stamp('2026-10-26T09:25:12.000Z'))
            self.assertEqual(row['messages'], [('user', 'first prompt'), ('assistant', 'answer one'),
                                               ('user', 'second prompt'), ('assistant', 'final answer')])
            self.assertEqual([(log['name'], log['command'], log['state']) for log in row['logs']],
                             [('Bash', 'git status --short', 'completed')])

    def test_cn_source_and_running_unknown(self):
        sid = 'fb6e5b20-f8f9-4e32-a1b2-1cb7a0e5c5f9'
        with tempfile.TemporaryDirectory() as folder, patch.object(Path, 'home', return_value=Path(folder)), \
                patch.dict(os.environ, {'QODER_CONFIG_DIR': '', 'QODERCN_CONFIG_DIR': ''}):
            root = Path(folder) / '.qoder-cn' / 'projects'
            write_session(root / 'E--work-beta' / (sid + '.jsonl'), [
                {'type': 'workspace-directories', 'sessionId': sid, 'directories': ['E:\\work\\beta']},
                {'type': 'runtime-config', 'sessionId': sid, 'model': 'auto', 'reasoningEffort': None,
                 'timestamp': 1794275308000},
                {'type': 'user', 'uuid': 'u1', 'timestamp': '2026-11-10T01:48:28.949Z',
                 'message': {'role': 'user', 'content': [{'type': 'text', 'text': '查一下登录'}]},
                 'origin': {'kind': 'human'}},
                {'type': 'assistant', 'uuid': 'a1', 'timestamp': '2026-11-10T01:48:32.332Z',
                 'message': {'id': 'm1', 'role': 'assistant', 'model': 'lmodel', 'stop_reason': 'tool_use',
                             'content': [{'type': 'text', 'text': '我先检查代码。'},
                                         {'type': 'tool_use', 'id': 't1', 'name': 'Read',
                                          'input': {'file_path': 'src/login.ts'}}]}},
                {'type': 'user', 'uuid': 'u2', 'timestamp': '2026-11-10T01:48:33.000Z',
                 'message': {'role': 'user', 'content': [{'type': 'tool_result', 'tool_use_id': 't1',
                                                           'is_error': True, 'content': 'missing'}]}},
            ])
            rows = qoder.collect()
            self.assertEqual(len(rows), 1)
            row = rows[0]
            self.assertEqual((row['id'], row['source'], row['project'], row['workspace']),
                             ('qoder-cn:' + sid, 'Qoder CN', 'beta', 'E:\\work\\beta'))
            self.assertEqual((row['model'], row['status'], row['count']), ('QoDuck', 'unknown', 1))
            self.assertNotIn('effort', row)
            self.assertEqual(row['logs'][0]['state'], 'failed')
            self.assertEqual(row['messages'], [('user', '查一下登录'), ('assistant', '我先检查代码。')])

    def test_friendly_model_names_and_automated_sessions(self):
        real = 'fb6e5b20-f8f9-4e32-a1b2-1cb7a0e5c5f9'
        wiki = '11111111-2222-3333-4444-555555555555'
        card = '66666666-7777-8888-9999-aaaaaaaaaaaa'
        with tempfile.TemporaryDirectory() as folder, patch.object(Path, 'home', return_value=Path(folder)), \
                patch.dict(os.environ, {'QODER_CONFIG_DIR': '', 'QODERCN_CONFIG_DIR': ''}):
            home = Path(folder)
            root = home / '.qoder-cn' / 'projects'
            auth = home / '.qoder-cn' / '.auth'
            auth.mkdir(parents=True)
            (auth / 'dynamic-texts.json').write_text(json.dumps({'locales': {
                'en': {'modelSelector.item.dfmodel': 'DeepSeek-Flash',
                       'modelSelector.item.dfmodel.description': 'ignored',
                       'modelSelector.item.qfmodel': 'Qwen3.8-Flash'}}}), encoding='utf8')
            write_session(root / 'proj' / (real + '.jsonl'), [
                {'type': 'user', 'uuid': 'u1', 'timestamp': '2026-11-10T01:48:28.949Z',
                 'message': {'role': 'user', 'content': [{'type': 'text',
                    'text': '修复这个\n\n附件引用：\n- 文件：C:\\Users\\demo\\shot.png'}]},
                 'origin': {'kind': 'human'}, 'requestSetId': '7c0d4f7c-1111-2222-3333-444444444444'},
                {'type': 'assistant', 'uuid': 'a1', 'timestamp': '2026-11-10T01:48:32.332Z',
                 'message': {'id': 'm1', 'role': 'assistant', 'model': 'dfmodel', 'stop_reason': 'end_turn',
                             'content': [{'type': 'text', 'text': '好了'}]}},
            ])
            write_session(root / 'proj' / (wiki + '.jsonl'), [
                {'type': 'user', 'uuid': 'u1', 'timestamp': '2026-11-10T01:00:00Z',
                 'message': {'role': 'user', 'content': [{'type': 'text', 'text': 'The following is the core objective of the document: <documentation_objective> 生成知识库'}]},
                 'origin': {'kind': 'human'}, 'requestSetId': 'wiki:abc'},
                {'type': 'assistant', 'uuid': 'a1', 'timestamp': '2026-11-10T01:00:02Z',
                 'message': {'id': 'm1', 'role': 'assistant', 'model': 'qfmodel', 'stop_reason': 'end_turn',
                             'content': [{'type': 'text', 'text': 'done'}]}},
            ])
            write_session(root / 'proj' / (card + '.jsonl'), [
                {'type': 'user', 'uuid': 'u1', 'timestamp': '2026-11-10T01:05:00Z',
                 'message': {'role': 'user', 'content': [{'type': 'text', 'text': '生成知识卡片'}]},
                 'origin': {'kind': 'human'}, 'requestSetId': 'knowledge-card:xyz'},
            ])
            rows = qoder.collect()
            self.assertEqual([row['id'] for row in rows], ['qoder-cn:' + real])
            row = rows[0]
            self.assertEqual(row['model'], 'DeepSeek-Flash')
            self.assertEqual(row['title'], '修复这个')

    def test_model_names_fall_back_to_builtin_table(self):
        sid = '766089f1-d262-4a51-abbb-d1d1461ea71d'
        with tempfile.TemporaryDirectory() as folder, patch.object(Path, 'home', return_value=Path(folder)), \
                patch.dict(os.environ, {'QODER_CONFIG_DIR': '', 'QODERCN_CONFIG_DIR': ''}):
            root = Path(folder) / '.qoder' / 'projects'
            write_session(root / 'proj' / (sid + '.jsonl'), [
                {'type': 'user', 'uuid': 'u1', 'timestamp': '2026-11-10T01:48:28.949Z',
                 'message': {'role': 'user', 'content': [{'type': 'text', 'text': 'hi'}]},
                 'origin': {'kind': 'human'}},
                {'type': 'assistant', 'uuid': 'a1', 'timestamp': '2026-11-10T01:48:32.332Z',
                 'message': {'id': 'm1', 'role': 'assistant', 'model': 'byok:qoder-custom-id/mimo-v2.6-flash',
                             'stop_reason': 'end_turn', 'content': [{'type': 'text', 'text': 'yo'}]}},
            ])
            rows = qoder.collect()
            self.assertEqual(rows[0]['model'], 'mimo-v2.6-flash')

    def test_corrupt_and_empty_files(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(Path, 'home', return_value=Path(folder)), \
                patch.dict(os.environ, {'QODER_CONFIG_DIR': '', 'QODERCN_CONFIG_DIR': ''}):
            root = Path(folder) / '.qoder-cn' / 'projects'
            (root / 'empty').mkdir(parents=True)
            (root / 'empty' / 'blank.jsonl').write_text('\nnot json\n', encoding='utf8')
            rows = qoder.collect()
            self.assertEqual(rows, [])

    def test_recent_detail_limit(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(Path, 'home', return_value=Path(folder)), \
                patch.dict(os.environ, {'QODER_CONFIG_DIR': '', 'QODERCN_CONFIG_DIR': ''}):
            root = Path(folder) / '.qoder-cn' / 'projects'
            for index in range(qoder.DETAIL + 1):
                sid = f'{index:08d}-1111-2222-3333-{index:012d}'
                path = root / 'proj' / (sid + '.jsonl')
                write_session(path, [
                    {'type': 'workspace-directories', 'sessionId': sid, 'directories': ['E:\\work\\proj']},
                    {'type': 'user', 'uuid': 'u1', 'timestamp': '2026-11-10T00:00:00Z',
                     'message': {'role': 'user', 'content': [{'type': 'text', 'text': 'prompt ' + str(index)}]},
                     'origin': {'kind': 'human'}, 'sessionId': sid},
                ])
                stamp = 1794275308 + index * 60
                os.utime(path, (stamp, stamp))
            rows = qoder.collect()
            self.assertEqual(len(rows), qoder.DETAIL + 1)
            self.assertIn('messages', rows[0])
            self.assertNotIn('messages', rows[-1])
