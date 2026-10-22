"""Scenario contracts: backend/web, Android channels, PC golden verification and handoff."""
import copy
import importlib.util
from pathlib import Path
import tempfile
import unittest

from test_workflow import base, runtime_facts, repo, SCOPE, workflow


class ContractTests(unittest.TestCase):
    def test_java_web_has_one_shared_integration_check_and_derived_views(self):
        facts = runtime_facts()
        facts['repositories'] = [repo('api'), repo('web')]
        facts['extensions'] = {'repository_scopes': {'api': dict(SCOPE), 'web': dict(SCOPE)},
                               'check_repositories': {'C1': ['api', 'web']}}
        self.assertEqual([], workflow.validate_facts(facts))
        views = workflow.repository_views(facts)
        for name in ['api', 'web']:
            self.assertEqual(['C1'], views[name]['runtime_checks']['check_ids'])
        self.assertNotIn('repository_delivery', facts['extensions'])

    def test_android_one_channel_unrun_prevents_combined_pass(self):
        facts = runtime_facts()
        waiting = copy.deepcopy(facts['checks'][0])
        waiting.update(id='CHANNEL_B', status='not-run', version=None, environment=None, method=None,
                       exit_code=None, executed_cases=None, source_ids=[], reason='device/channel environment unavailable')
        waiting.pop('case_counts')
        facts['checks'].append(waiting)
        facts['delivery']['runtime_checks'].update(status='not-run', check_ids=['C1', 'CHANNEL_B'], reason='one channel pending')
        self.assertEqual([], workflow.validate_facts(facts))
        facts['delivery']['runtime_checks']['status'] = 'passed'
        self.assertTrue(workflow.validate_facts(facts))

    def test_pc_golden_failure_cannot_be_hidden_by_incomplete_print_test(self):
        facts = runtime_facts()
        facts['checks'][0].update(status='not-run', reason='print pending', case_counts={'total': 1, 'failures': 1, 'errors': 0, 'skipped': 0})
        facts['delivery']['runtime_checks'].update(status='not-run', reason='print pending')
        self.assertTrue(any('known failures' in e for e in workflow.validate_facts(facts)))
        facts['checks'][0]['status'] = 'failed'
        facts['delivery']['runtime_checks']['status'] = 'failed'
        self.assertEqual([], workflow.validate_facts(facts))

    def test_not_applicable_does_not_carry_observed_runs(self):
        facts = runtime_facts()
        facts['checks'][0].update(status='not-applicable', reason='out of scope')
        facts['delivery']['runtime_checks'].update(status='not-applicable', reason='out of scope')
        self.assertTrue(any('not-applicable cannot carry' in e for e in workflow.validate_facts(facts)))

    def test_handoff_references_real_decisions_and_requirement_acceptance(self):
        facts = runtime_facts()
        facts['sources'] += [{'id': 'R', 'type': 'document', 'locator': 'spec.md#req-1', 'sha256': None},
                             {'id': 'A', 'type': 'approval', 'locator': 'synthetic reviewer record', 'sha256': None}]
        facts['extensions']['handoff'] = {'objective': 'approved change', 'next_action': 'review MR draft',
            'context_source_ids': ['R'], 'requirement_source_ids': ['R'], 'design_source_ids': [],
            'decision_source_ids': ['A'], 'acceptance': [{'id': 'REQ-1', 'text': 'observable result', 'source_ids': ['R'], 'check_ids': ['C1']}]}
        self.assertEqual([], workflow.validate_facts(facts))
        facts['extensions']['handoff']['decision_source_ids'] = ['E1']
        self.assertTrue(workflow.validate_facts(facts))
        facts['extensions']['handoff']['acceptance'][0]['check_ids'] = ['missing']
        self.assertTrue(any('unknown check' in e for e in workflow.validate_facts(facts)))

    def test_simple_task_template_has_no_handoff_or_receipt_requirement(self):
        self.assertEqual([], workflow.validate_facts(base()))

    def test_unmapped_acceptance_is_not_run_in_derived_summary(self):
        facts = base()
        facts['extensions']['handoff'] = {'acceptance': [{'id': 'REQ-1', 'text': 'required behavior', 'check_ids': []}]}
        self.assertEqual('not-run', workflow.acceptance_views(facts)[0]['status'])

    def test_malformed_legacy_check_ids_fail_without_crash(self):
        facts = runtime_facts()
        facts['extensions']['repository_delivery'] = {'api': {'runtime_checks': {'status': 'passed', 'check_ids': [{}], 'reason': None}}}
        self.assertTrue(workflow.validate_facts(facts))

    def test_empty_multi_repo_mapping_rejected(self):
        facts = runtime_facts()
        facts['repositories'] = [repo('api')]
        facts['extensions'] = {'repository_scopes': {'api': dict(SCOPE)}, 'check_repositories': {'C1': []}}
        self.assertTrue(workflow.validate_facts(facts))

    def test_rule_snapshot_cannot_escape_selected_root(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(ValueError):
                workflow.snapshot(Path(folder), ['../outside'])


SPEC = importlib.util.spec_from_file_location('maintain', Path(__file__).resolve().parents[1] / 'maintain.py')
maintain = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(maintain)


class MaintenanceTests(unittest.TestCase):
    def test_wrong_workspace_is_an_input_error(self):
        with tempfile.TemporaryDirectory() as folder:
            for root in [Path(folder), Path(folder) / 'missing']:
                with self.assertRaises(ValueError):
                    maintain.require_framework(root)

    def test_alias_sync_preserves_invocation_policy_and_is_idempotent(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            skill = root / '.agents/skills/demo/SKILL.md'
            skill.parent.mkdir(parents=True)
            skill.write_text('---\nname: demo\ndescription: test\ndisable-model-invocation: true\n---\nMethod\n', encoding='utf-8')
            self.assertTrue(maintain.sync(root))
            self.assertFalse((root / '.claude').exists())
            maintain.sync(root, True)
            self.assertEqual([], maintain.sync(root))
            self.assertEqual([], maintain.check(root)['errors'])
            self.assertIn('disable-model-invocation: true', (root / '.claude/skills/demo/SKILL.md').read_text(encoding='utf-8'))

    def test_missing_repository_runtime_cannot_borrow_another_repository_pass(self):
        facts = runtime_facts()
        static = copy.deepcopy(facts['checks'][0])
        static.update(id='WEB_STATIC', kind='static')
        facts['checks'].append(static)
        facts['delivery']['static_checks'] = {'status': 'not-run', 'check_ids': ['WEB_STATIC'], 'reason': 'api static not recorded'}
        facts['repositories'] = [repo('api'), repo('web')]
        facts['extensions'] = {'repository_scopes': {'api': dict(SCOPE), 'web': dict(SCOPE)}, 'check_repositories': {'C1': 'api', 'WEB_STATIC': 'web'}}
        self.assertTrue(any('repository aggregate' in e for e in workflow.validate_facts(facts)))
        facts['delivery']['runtime_checks'].update(status='not-run', reason='web runtime not recorded')
        self.assertEqual([], workflow.validate_facts(facts))

    def test_broken_reference_and_orphan_alias_are_reported(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'AGENTS.md').write_text('[broken](missing.md)\n', encoding='utf-8')
            alias = root / '.claude/skills/old/SKILL.md'
            alias.parent.mkdir(parents=True)
            alias.write_text('old', encoding='utf-8')
            errors = maintain.check(root)['errors']
            self.assertTrue(any('broken file link' in e for e in errors))
            self.assertTrue(any('orphaned' in e for e in errors))
