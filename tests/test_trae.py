import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import trae_watch as trae


def line(record):
    return json.dumps(record, ensure_ascii=False)


class TraeTests(unittest.TestCase):
    def setUp(self):
        trae._CACHE.clear()

    def tearDown(self):
        trae._CACHE.clear()

    def test_missing_store(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(Path, 'home', return_value=Path(folder)), \
                patch.dict(os.environ, {'TRAECLI_HOME': '', 'TRAE_HOME': ''}):
            self.assertEqual(trae.collect(), [])

    def test_rollout_events_and_mutation(self):
        sid = '019fbcca-0000-7000-8000-00000000trae'
        with tempfile.TemporaryDirectory() as folder, patch.object(Path, 'home', return_value=Path(folder)), \
                patch.dict(os.environ, {'TRAECLI_HOME': '', 'TRAE_HOME': ''}):
            path = Path(folder) / '.trae' / 'cli' / 'sessions' / '2026' / '12' / '17' / (
                'rollout-2026-12-17T10-00-00-' + sid + '.jsonl')
            path.parent.mkdir(parents=True)
            path.write_text('\n'.join([
                line({'timestamp': '2026-12-17T10:00:00.000Z', 'type': 'session_meta',
                      'payload': {'id': sid, 'cwd': 'E:\\work\\gamma', 'originator': 'codex-tui'}}),
                line({'timestamp': '2026-12-17T10:00:00.100Z', 'type': 'response_item',
                      'payload': {'type': 'message', 'role': 'user',
                                  'content': [{'type': 'input_text', 'text': '<environment_context>runtime</environment_context>'}]}}),
                line({'timestamp': '2026-12-17T10:00:00.200Z', 'type': 'turn_context',
                      'payload': {'turn_id': 'turn-1', 'cwd': 'E:\\work\\gamma', 'model': 'trae-model', 'effort': 'medium'}}),
                line({'timestamp': '2026-12-17T10:00:00.300Z', 'type': 'event_msg',
                      'payload': {'type': 'task_started', 'turn_id': 'turn-1', 'model_context_window': 200000}}),
                line({'timestamp': '2026-12-17T10:00:00.500Z', 'type': 'event_msg',
                      'payload': {'type': 'user_message', 'turn_id': 'turn-1', 'message': 'build the widget'}}),
                line({'timestamp': '2026-12-17T10:00:00.600Z', 'type': 'event_msg',
                      'payload': {'type': 'item_completed', 'turn_id': 'turn-1',
                                  'item': {'type': 'UserMessage', 'id': 'msg-user',
                                           'content': [{'type': 'text', 'text': 'build the widget'}]}}}),
                line({'timestamp': '2026-12-17T10:00:00.700Z', 'type': 'history_mutation',
                      'payload': {'operation': 'append', 'turn_id': 'turn-1', 'items': [
                          {'type': 'message', 'role': 'user',
                           'content': [{'type': 'input_text', 'text': '<system-reminder>ignore</system-reminder>'}],
                           'internal_chat_message_metadata_passthrough': {'content_item_kinds': ['environments.environment_context']}},
                          {'type': 'function_call', 'call_id': 'call-1', 'name': 'exec',
                           'arguments': '{"command":["bash","-lc","npm test"]}'},
                          {'type': 'function_call_output', 'call_id': 'call-1',
                           'output': [{'type': 'input_text', 'text': 'ok'}]},
                      ]}}),
                line({'timestamp': '2026-12-17T10:00:00.710Z', 'type': 'response_item',
                      'payload': {'type': 'function_call', 'call_id': 'call-1', 'name': 'exec',
                                  'arguments': '{"command":["bash","-lc","npm test"]}'}}),
                line({'timestamp': '2026-12-17T10:00:00.800Z', 'type': 'session_meta',
                      'payload': {'id': sid, 'cwd': 'E:\\work\\gamma'}}),
                line({'timestamp': '2026-12-17T10:00:01.000Z', 'type': 'event_msg',
                      'payload': {'type': 'token_count', 'info': {'model_context_window': 200000,
                                                                  'last_token_usage': {'total_tokens': 1200}}}}),
                line({'timestamp': '2026-12-17T10:00:02.000Z', 'type': 'event_msg',
                      'payload': {'type': 'item_completed', 'turn_id': 'turn-1',
                                  'item': {'type': 'AgentMessage', 'id': 'msg-agent',
                                           'content': [{'type': 'Text', 'text': 'tests passed'}]}}}),
                line({'timestamp': '2026-12-17T10:00:02.100Z', 'type': 'event_msg',
                      'payload': {'type': 'task_complete', 'turn_id': 'turn-1', 'last_agent_message': 'tests passed'}}),
            ]) + '\n', encoding='utf8')
            rows = trae.collect()
            self.assertEqual(len(rows), 1)
            row = rows[0]
            self.assertEqual(row['id'], 'trae:' + sid)
            self.assertEqual(row['source'], 'Trae')
            self.assertEqual(row['title'], 'build the widget')
            self.assertEqual(row['project'], 'gamma')
            self.assertEqual(row['workspace'], 'E:\\work\\gamma')
            self.assertEqual(row['model'], 'trae-model')
            self.assertEqual(row['effort'], 'medium')
            self.assertEqual(row['status'], 'completed')
            self.assertEqual(row['count'], 1)
            self.assertEqual(row['turnCount'], 1)
            self.assertEqual(row['context'], {'usedTokens': 1200, 'windowTokens': 200000})
            self.assertEqual(row['messages'], [('user', 'build the widget'), ('assistant', 'tests passed')])
            self.assertEqual([(log['name'], log['command'], log['state']) for log in row['logs']],
                             [('exec', 'bash -lc npm test', 'completed')])
            self.assertEqual(row['start'], trae._stamp('2026-12-17T10:00:00.000Z'))
            self.assertEqual(row['last'], trae._stamp('2026-12-17T10:00:02.100Z'))

    def test_incremental_torn_line_and_status(self):
        sid = '019fbcca-0000-7000-8000-000000000002'
        with tempfile.TemporaryDirectory() as folder, patch.object(Path, 'home', return_value=Path(folder)), \
                patch.dict(os.environ, {'TRAECLI_HOME': '', 'TRAE_HOME': ''}):
            path = Path(folder) / '.trae' / 'cli' / 'sessions' / '2026' / '12' / '17' / (
                'rollout-2026-12-17T10-00-00-' + sid + '.jsonl')
            path.parent.mkdir(parents=True)
            path.write_text('\n'.join([
                line({'timestamp': '2026-12-17T10:00:00.000Z', 'type': 'session_meta',
                      'payload': {'id': sid, 'cwd': 'E:\\work\\gamma'}}),
                line({'timestamp': '2026-12-17T10:00:00.100Z', 'type': 'event_msg',
                      'payload': {'type': 'task_started', 'turn_id': 'turn-1'}}),
                line({'timestamp': '2026-12-17T10:00:00.200Z', 'type': 'event_msg',
                      'payload': {'type': 'user_message', 'turn_id': 'turn-1', 'message': 'first'}}),
            ]) + '\n', encoding='utf8')
            rows = trae.collect()
            self.assertEqual((rows[0]['status'], rows[0]['messages']), ('running', [('user', 'first')]))
            self.assertEqual(rows[0]['turnStart'], trae._stamp('2026-12-17T10:00:00.100Z'))

            with path.open('a', encoding='utf8', newline='\n') as stream:
                stream.write(line({'timestamp': '2026-12-17T10:00:01.000Z', 'type': 'response_item',
                                   'payload': {'type': 'message', 'role': 'assistant',
                                               'content': [{'type': 'output_text', 'text': 'partial answer'}]}}) + '\n')
                stream.write('{"timestamp":"2026-12-17T10:00:02.000Z","type":"event_msg","payload":')
            rows = trae.collect()
            self.assertEqual(rows[0]['status'], 'running')
            self.assertEqual(rows[0]['messages'], [('user', 'first'), ('assistant', 'partial answer')])
            self.assertEqual(rows[0]['preview'], 'partial answer')

            with path.open('ab') as stream:
                stream.write(b'{"type":"task_complete","turn_id":"turn-1","last_agent_message":"partial answer"}}\n')
            rows = trae.collect()
            self.assertEqual(rows[0]['status'], 'completed')
            self.assertEqual(rows[0]['messages'], [('user', 'first'), ('assistant', 'partial answer')])
            self.assertEqual(rows[0]['turnCount'], 1)

    def test_aborted_and_failed_events(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(Path, 'home', return_value=Path(folder)), \
                patch.dict(os.environ, {'TRAECLI_HOME': '', 'TRAE_HOME': ''}):
            root = Path(folder) / '.trae' / 'cli' / 'sessions' / '2026' / '12' / '17'
            root.mkdir(parents=True)
            for index, event in enumerate(('turn_aborted', 'turn_failed')):
                sid = f'019fbcca-0000-7000-8000-00000000000{index}'
                (root / ('rollout-2026-12-17T10-00-00-' + sid + '.jsonl')).write_text('\n'.join([
                    line({'timestamp': '2026-12-17T10:00:00.000Z', 'type': 'session_meta',
                          'payload': {'id': sid, 'cwd': 'E:\\work\\gamma'}}),
                    line({'timestamp': '2026-12-17T10:00:01.000Z', 'type': 'event_msg',
                          'payload': {'type': 'task_started', 'turn_id': 'turn-1'}}),
                    line({'timestamp': '2026-12-17T10:00:02.000Z', 'type': 'event_msg',
                          'payload': {'type': event, 'turn_id': 'turn-1'}}),
                ]) + '\n', encoding='utf8')
            rows = {row['id']: row for row in trae.collect()}
            self.assertEqual(rows['trae:019fbcca-0000-7000-8000-000000000000']['status'], 'interrupted')
            self.assertEqual(rows['trae:019fbcca-0000-7000-8000-000000000001']['status'], 'failed')
