"""Temporary real Git repositories test current working-tree evidence, not HEAD alone."""
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

SPEC = importlib.util.spec_from_file_location('hub_evidence', Path(__file__).resolve().parents[1] / 'evidence.py')
evidence = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(evidence)
LABELS = {'command': 'synthetic test', 'toolchain': 'synthetic-v1', 'environment': 'isolated fixture'}


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='hub evidence spaces ')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.repo = self.root / 'api'
        self.repo.mkdir()
        self.run_git('init', '-q')
        (self.repo / 'src').mkdir()
        (self.repo / 'src/main.txt').write_text('v1', encoding='utf-8')
        (self.repo / '.gitignore').write_text('ignored/\n', encoding='utf-8')
        self.run_git('add', '.')
        self.run_git('-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid', '-c', 'commit.gpgsign=false', 'commit', '-qm', 'synthetic baseline')
        (self.root / 'report.xml').write_text('synthetic report', encoding='utf-8')

    def run_git(self, *args):
        result = subprocess.run(['git', '-C', str(self.repo), *args], capture_output=True, env=dict(os.environ, GIT_OPTIONAL_LOCKS='0'))
        self.assertEqual(0, result.returncode, result.stderr)
        return result.stdout

    def receipt(self):
        return evidence.capture(self.root, ['api/src', 'report.xml'], ['api'], LABELS)

    def test_current_and_untracked_change(self):
        receipt = self.receipt()
        self.assertEqual('current', evidence.compare(self.root, receipt, LABELS)['status'])
        (self.repo / 'src/new.txt').write_text('untracked', encoding='utf-8')
        result = evidence.compare(self.root, receipt, LABELS)
        self.assertEqual('stale', result['status'])
        self.assertIn('api/src/new.txt', result['changed']['files'])

    def test_same_size_dirty_file_and_report_are_not_head_evidence(self):
        receipt = self.receipt()
        (self.repo / 'src/main.txt').write_text('v2', encoding='utf-8')
        (self.root / 'report.xml').write_text('changed report', encoding='utf-8')
        result = evidence.compare(self.root, receipt, LABELS)
        self.assertEqual(['api/src/main.txt', 'report.xml'], result['changed']['files'])

    def test_index_changes_even_with_identical_working_tree(self):
        receipt = self.receipt()
        p = self.repo / 'src/main.txt'
        p.write_text('staged version', encoding='utf-8')
        self.run_git('add', 'src/main.txt')
        p.write_text('v1', encoding='utf-8')
        result = evidence.compare(self.root, receipt, LABELS)
        self.assertEqual([], result['changed']['files'])
        self.assertEqual(['api'], result['changed']['repositories'])

    def test_head_changes_invalidate_even_outside_selected_files(self):
        receipt = self.receipt()
        self.run_git('-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid', '-c', 'commit.gpgsign=false', 'commit', '--allow-empty', '-qm', 'new revision')
        self.assertEqual('stale', evidence.compare(self.root, receipt, LABELS)['status'])

    def test_missing_report_and_missing_environment_are_unknown(self):
        receipt = self.receipt()
        self.assertEqual('unknown', evidence.compare(self.root, receipt)['status'])
        (self.root / 'report.xml').unlink()
        self.assertEqual('unknown', evidence.compare(self.root, receipt, LABELS)['status'])

    def test_directory_is_bounded_and_ignored_report_must_be_explicit(self):
        (self.repo / 'ignored').mkdir()
        (self.repo / 'ignored/report.xml').write_text('report', encoding='utf-8')
        receipt = evidence.capture(self.root, ['api'], ['api'], LABELS)
        self.assertNotIn('api/ignored/report.xml', receipt['files'])
        receipt = evidence.capture(self.root, ['api', 'api/ignored/report.xml'], ['api'], LABELS)
        self.assertIn('api/ignored/report.xml', receipt['files'])
        with self.assertRaises(ValueError):
            evidence.capture(self.root, ['api/src'], [], LABELS)

    def test_paths_sensitive_inputs_and_unknown_format_fail_closed(self):
        for name in ('../outside', 'C:/outside', 'C:outside', '/outside', 'api/*', 'api/.env'):
            with self.subTest(name=name), self.assertRaises(ValueError):
                evidence.capture(self.root, [name], [], LABELS)
        with self.assertRaises(ValueError):
            evidence.compare(self.root, {'kind': 'hub-evidence', 'format_version': 99}, LABELS)

    def test_resume_binds_facts_sources_and_current_execution_identity(self):
        w = evidence.workflow_module()
        facts = w.load_json(w.ROOT / 'workflows/templates/task-facts.json')
        facts['extensions'] = {}
        facts['sources'] = [{'id': 'E', 'type': 'execution', 'locator': 'report.xml', 'sha256': evidence.file_hash(self.root / 'report.xml')}]
        facts['checks'] = [{'id': 'C', 'kind': 'runtime', 'status': 'passed', 'version': 'synthetic-v1', 'environment': 'fixture', 'method': 'synthetic test', 'exit_code': 0, 'executed_cases': 1, 'source_ids': ['E'], 'reason': None}]
        facts['delivery']['runtime_checks'] = {'status': 'passed', 'check_ids': ['C'], 'reason': None}
        path = self.root / 'facts.json'
        path.write_text(json.dumps(facts), encoding='utf-8')
        receipt = evidence.capture(self.root, ['facts.json', 'report.xml', 'api/src'], ['api'], LABELS)
        result = evidence.resume(self.root, path, receipt, LABELS)
        self.assertEqual([], result['errors'])
        self.assertEqual('passed', result['effective_checks'][0]['effective_status'])
        (self.repo / 'src/main.txt').write_text('changed', encoding='utf-8')
        result = evidence.resume(self.root, path, receipt, LABELS)
        self.assertEqual('passed', result['effective_checks'][0]['recorded_status'])
        self.assertEqual('not-run', result['effective_checks'][0]['effective_status'])
        self.assertNotIn('delivery', result)
        self.assertEqual('passed', result['recorded_delivery']['runtime_checks']['status'])
        self.assertEqual('not-run', result['effective_delivery']['runtime_checks']['status'])
        self.assertEqual('passed', json.loads(path.read_text())['checks'][0]['status'])

    def test_incomplete_receipt_cannot_resume_passed_check(self):
        w = evidence.workflow_module()
        facts = w.load_json(w.ROOT / 'workflows/templates/task-facts.json')
        facts['extensions'] = {}
        path = self.root / 'facts.json'
        path.write_text(json.dumps(facts), encoding='utf-8')
        receipt = self.receipt()
        result = evidence.resume(self.root, path, receipt, LABELS)
        self.assertEqual('unknown', result['evidence']['status'])
        self.assertTrue(result['evidence']['binding_gaps'])

    def test_malformed_facts_yield_errors_without_traceback(self):
        path = self.root / 'facts.json'
        for malformed in [[], {'checks': 5}]:
            path.write_text(json.dumps(malformed), encoding='utf-8')
            receipt = evidence.capture(self.root, ['facts.json'], [], LABELS)
            result = evidence.resume(self.root, path, receipt, LABELS)
            self.assertTrue(result['errors'])
            self.assertEqual([], result['effective_checks'])


if __name__ == '__main__':
    unittest.main()
