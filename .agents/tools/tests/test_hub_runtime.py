"""Trellis adapter behavior in isolated synthetic workspaces, no business repos."""
import copy
import errno
import hashlib
import subprocess
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

from test_workflow import runtime_facts, repo, SCOPE

SCRIPT_ROOT = Path(__file__).resolve().parents[3] / '.trellis/scripts'
sys.path.insert(0, str(SCRIPT_ROOT))
spec = importlib.util.spec_from_file_location('trellis_hub', SCRIPT_ROOT / 'hub.py')
hub = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hub)
from common import io as trellis_io


class RuntimeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        for name, content in {'POLICY.md': 'policy', 'WORKFLOW.md': 'quality',
                              'AGENTS.md': 'entry', 'CLAUDE.md': '@AGENTS.md\n',
                              '.trellis/workflow.md': 'phases', 'api/AGENTS.md': 'api contract',
                              'api/source.py': 'original', 'web/source.js': 'other project'}.items():
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding='utf-8')

    def create(self, slug='date-boundary', selected=None):
        return hub.create(self.root, 'Synthetic date boundary', 'Fix inclusive boundary', slug, selected or ['api'])['task']

    def facts(self, name, selected=None):
        selected = selected or ['api']
        data = hub.read_json(self.root / name / 'task.json')
        facts = runtime_facts()
        report = self.root / name / 'test-report.txt'
        report.write_text('Synthetic run: one test executed; zero failures.', encoding='utf-8')
        facts['sources'][0].update(locator=report.relative_to(self.root).as_posix(), sha256=hashlib.sha256(report.read_bytes()).hexdigest())
        facts.update(task_id=data['createdAt'] + '-' + data['id'], date=data['createdAt'])
        facts['repositories'] = [repo(p) for p in selected]
        static = copy.deepcopy(facts['checks'][0])
        static.update(id='S1', kind='static')
        facts['checks'].append(static)
        facts['delivery']['implementation'] = {'status': 'done', 'source_ids': ['E1'], 'reason': None}
        facts['delivery']['static_checks'] = {'status': 'passed', 'check_ids': ['S1'], 'reason': None}
        facts['extensions'] = {'check_repositories': {'C1': selected, 'S1': selected},
                               'repository_scopes': {p: dict(SCOPE) for p in selected}}
        self.assertEqual([], hub.workflow.validate_facts(facts))
        path = self.root / name / 'facts.json'
        path.write_text(json.dumps(facts), encoding='utf-8')
        self.assertEqual([], hub.workflow.summary(path, facts)['errors'])
        return path.relative_to(self.root).as_posix(), facts

    def ready(self, name):
        hub.transition(self.root, name, 'in_progress')
        hub.transition(self.root, name, 'dev_done')

    def test_check_reports_are_automatically_bound_and_must_match_digest(self):
        name = self.create()
        self.ready(name)
        facts_name, facts = self.facts(name)
        # Omitting --path report must still bind the actual execution source.
        hub.verify(self.root, name, facts_name, ['api/source.py'])
        report = self.root / name / 'test-report.txt'
        receipt = hub.read_json(self.root / name / 'verification-receipt.json')
        self.assertIn(report.relative_to(self.root).as_posix(), receipt['files'])
        report.write_text('Modified report', encoding='utf-8')
        self.assertEqual('stale', hub.state(self.root, name)['verification']['status'])
        with self.assertRaises(ValueError):
            hub.transition(self.root, name, 'completed')
        with self.assertRaises(ValueError):
            hub.verify(self.root, name, facts_name, ['api/source.py'])

    def test_file_only_receipt_cannot_complete_a_git_project(self):
        name = self.create()
        self.ready(name)
        facts_name, _ = self.facts(name)
        hub.verify(self.root, name, facts_name, ['api/source.py'])
        self.assertEqual('current', hub.state(self.root, name)['verification']['status'])
        git_metadata = self.root / 'api/.git'
        for kind in ['directory', 'worktree-file']:
            with self.subTest(kind=kind):
                if kind == 'directory':
                    git_metadata.mkdir()
                else:
                    git_metadata.write_text('gitdir: not-to-be-read', encoding='utf-8')
                try:
                    state = hub.state(self.root, name)
                    self.assertEqual('unknown', state['verification']['status'])
                    self.assertIn('Repository revision is not bound: api', state['verification']['binding_gaps'])
                    with self.assertRaises(ValueError):
                        hub.transition(self.root, name, 'completed')
                    self.assertEqual('dev_done', hub.state(self.root, name)['status'])
                finally:
                    if kind == 'directory':
                        git_metadata.rmdir()
                    else:
                        git_metadata.unlink()
        self.assertEqual('current', hub.state(self.root, name)['verification']['status'])

    def test_legacy_cli_accepts_bound_trellis_directory(self):
        name = self.create()
        facts_name, _ = self.facts(name)
        cli = SCRIPT_ROOT.parents[1] / '.agents/tools/workflow.py'
        result = subprocess.run([sys.executable, '-B', str(cli), 'validate', str(self.root / facts_name)],
                                capture_output=True, text=True, encoding='utf-8')
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual([], json.loads(result.stdout)['errors'])

    def test_atomic_json_write_handles_file_type_specific_storage(self):
        target = self.root / 'protected.json'
        real_replace = trellis_io.os.replace

        def replace(source, destination):
            if Path(source).suffix != Path(destination).suffix:
                raise OSError(errno.EXDEV, 'storage domains differ by file type')
            return real_replace(source, destination)

        with mock.patch.object(trellis_io.os, 'replace', side_effect=replace):
            self.assertTrue(trellis_io.write_json(target, {'status': 'planning'}))
            self.assertEqual({'status': 'planning'}, json.loads(target.read_text()))
            self.assertTrue(trellis_io.write_json(target, {'status': 'in_progress'}))
            self.assertEqual({'status': 'in_progress'}, json.loads(target.read_text()))
        self.assertFalse(list(self.root.glob('.protected.json.*')))

    def test_new_member_needs_no_developer_or_business_init(self):
        name = self.create()
        task = hub.read_json(self.root / name / 'task.json')
        self.assertEqual('planning', task['status'])
        self.assertEqual(['api'], task['hub']['projects'])
        self.assertFalse((self.root / '.trellis/.developer').exists())
        self.assertEqual(['AGENTS.md', 'source.py'], sorted(p.name for p in (self.root / 'api').iterdir()))
        self.assertIsNone(task['branch'])
        self.assertFalse((self.root / '.trellis/.current-task').exists())

    def test_workspace_discovers_new_projects_without_a_config(self):
        self.assertEqual(['api', 'web'], [p['name'] for p in hub.workspace(self.root)['projects']])

    def test_invalid_config_cannot_fall_back_to_other_projects(self):
        config = self.root / 'workflow.workspace.json'
        for value in ['bad json', '{"projects":["missing"]}', '{"projects":["api","api"]}',
                      '{"projects":["../outside"]}', '{"projects":["api"],"extra":true}']:
            with self.subTest(value=value):
                config.write_text(value, encoding='utf-8')
                with self.assertRaises(ValueError):
                    hub.workspace(self.root)
                self.assertFalse((self.root / '.trellis/tasks').exists())

    def test_creation_collision_preserves_original_task(self):
        name = self.create()
        path = self.root / name / 'task.json'
        before = path.read_bytes()
        with self.assertRaises(ValueError):
            self.create()
        self.assertEqual(before, path.read_bytes())

    def test_context_materializes_phase_specific_contract(self):
        name = self.create()
        path = self.root / 'api/spec.md'
        path.write_text('Inclusive boundary: exactly at end is accepted.', encoding='utf-8')
        with (self.root / name / 'check.jsonl').open('a', encoding='utf-8') as stream:
            stream.write(json.dumps({'file': 'api/spec.md', 'reason': 'REQ-1'}) + '\n')
        implement = hub.context(self.root, name, 'implement')
        checked = hub.context(self.root, name, 'check')
        self.assertNotIn('api/spec.md', [d['file'] for d in implement['documents']])
        self.assertEqual(path.read_text(), next(d['content'] for d in checked['documents'] if d['file'] == 'api/spec.md'))
        nested = self.root / name / 'research/acceptance.md'
        nested.parent.mkdir()
        nested.write_text('Task-local acceptance evidence', encoding='utf-8')
        with (self.root / name / 'check.jsonl').open('a', encoding='utf-8') as stream:
            stream.write(json.dumps({'file': nested.relative_to(self.root).as_posix()}) + '\n')
        self.assertIn('Task-local acceptance evidence', [d['content'] for d in hub.context(self.root, name, 'check')['documents']])

    def test_scope_credentials_empty_binary_and_directory_entries_fail_closed(self):
        name = self.create()
        (self.root / 'api/.env').write_text('synthetic credential', encoding='utf-8')
        (self.root / 'api/binary.bin').write_bytes(b'\x00\xff')
        for entry in [{'file': 'web/source.js'}, {'file': 'api/.env'}, {'file': '../outside'},
                      {'file': 'api/binary.bin'}, {'file': 'api', 'type': 'directory'}, {}]:
            with self.subTest(entry=entry):
                (self.root / name / 'check.jsonl').write_text(json.dumps(entry) + '\n', encoding='utf-8')
                with self.assertRaises((ValueError, UnicodeError)):
                    hub.context(self.root, name, 'check')
        (self.root / name / 'check.jsonl').write_text('', encoding='utf-8')
        with self.assertRaises(ValueError):
            hub.context(self.root, name, 'check')

    def test_reading_context_and_state_creates_no_files(self):
        name = self.create()
        before = {p.relative_to(self.root): p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        hub.context(self.root, name, 'implement')
        hub.state(self.root, name)
        after = {p.relative_to(self.root): p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        self.assertEqual(before, after)

    def test_two_chats_keep_independent_task_status(self):
        first, second = self.create('first-chat'), self.create('second-chat')
        hub.transition(self.root, first, 'in_progress')
        self.assertEqual('planning', hub.state(self.root, second)['status'])
        self.assertEqual('in_progress', hub.state(self.root, first)['status'])

    def test_lifecycle_cannot_skip_checks(self):
        name = self.create()
        with self.assertRaises(ValueError):
            hub.transition(self.root, name, 'completed')
        self.ready(name)
        with self.assertRaises(ValueError):
            hub.transition(self.root, name, 'completed')
        self.assertEqual('dev_done', hub.state(self.root, name)['status'])

    def test_verify_complete_and_source_change_invalidates_evidence(self):
        name = self.create()
        self.ready(name)
        facts, _ = self.facts(name)
        hub.verify(self.root, name, facts, ['api/source.py'])
        self.assertEqual('completed', hub.transition(self.root, name, 'completed')['status'])
        (self.root / 'api/source.py').write_text('changed after verification', encoding='utf-8')
        self.assertEqual('stale', hub.state(self.root, name)['verification']['status'])
        hub.transition(self.root, name, 'in_progress')
        self.assertEqual('not-run', hub.state(self.root, name)['verification']['status'])

    def test_report_or_contract_change_invalidates_check(self):
        for target in ['api/contract.md', 'api/report.txt']:
            with self.subTest(target=target):
                name = self.create('contract' if 'contract' in target else 'report')
                path = self.root / target
                path.write_text('original evidence', encoding='utf-8')
                with (self.root / name / 'implement.jsonl').open('a', encoding='utf-8') as stream:
                    stream.write(json.dumps({'file': target, 'reason': 'contract/evidence'}) + '\n')
                self.ready(name)
                facts, _ = self.facts(name)
                hub.verify(self.root, name, facts, ['api/source.py', target])
                path.write_text('changed evidence', encoding='utf-8')
                with self.assertRaises(ValueError):
                    hub.transition(self.root, name, 'completed')

    def test_multirepo_missing_one_repository_runtime_cannot_complete(self):
        name = self.create(selected=['api', 'web'])
        self.ready(name)
        facts_name, facts = self.facts(name, ['api', 'web'])
        facts['extensions']['check_repositories']['C1'] = ['api']
        facts['delivery']['runtime_checks'].update(status='not-run', reason='web runtime pending')
        (self.root / facts_name).write_text(json.dumps(facts), encoding='utf-8')
        with self.assertRaises(ValueError):
            hub.verify(self.root, name, facts_name, ['api/source.py', 'web/source.js'])
        self.assertEqual('dev_done', hub.state(self.root, name)['status'])

    def test_facts_for_other_task_and_incomplete_implementation_are_rejected(self):
        name = self.create()
        self.ready(name)
        facts_name, facts = self.facts(name)
        for field, value in [('task_id', facts['date'] + '-other-task'), ('implementation', 'not-run')]:
            invalid = copy.deepcopy(facts)
            if field == 'task_id':
                invalid[field] = value
            else:
                invalid['delivery']['implementation'] = {'status': value, 'source_ids': [], 'reason': 'pending'}
            (self.root / facts_name).write_text(json.dumps(invalid), encoding='utf-8')
            with self.assertRaises(ValueError):
                hub.verify(self.root, name, facts_name, ['api/source.py'])

    def test_zero_and_skipped_cases_do_not_turn_green(self):
        name = self.create()
        self.ready(name)
        facts_name, facts = self.facts(name)
        for counts in [{'total': 0, 'failures': 0, 'errors': 0, 'skipped': 0},
                       {'total': 2, 'failures': 0, 'errors': 0, 'skipped': 1}]:
            invalid = copy.deepcopy(facts)
            invalid['checks'][0].update(case_counts=counts, executed_cases=counts['total'] - counts['skipped'])
            (self.root / facts_name).write_text(json.dumps(invalid), encoding='utf-8')
            with self.assertRaises(ValueError):
                hub.verify(self.root, name, facts_name, ['api/source.py'])


if __name__ == '__main__':
    unittest.main()
