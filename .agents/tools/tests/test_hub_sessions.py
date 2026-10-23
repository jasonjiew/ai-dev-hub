"""Task-scoped journal recovery with the vendored Trellis writer."""
import copy
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import unittest
from unittest import mock

import test_hub_runtime as runtime

hub = runtime.hub


class SessionTests(unittest.TestCase):
    setUp = runtime.RuntimeTests.setUp
    create = runtime.RuntimeTests.create
    facts = runtime.RuntimeTests.facts
    ready = runtime.RuntimeTests.ready

    def snapshot(self):
        return {p.relative_to(self.root).as_posix(): p.read_bytes()
                for p in self.root.rglob('*') if p.is_file()}

    def test_fresh_read_only_resume_creates_nothing(self):
        before = self.snapshot()
        result = hub.resume(self.root, ['api'])
        self.assertEqual('none', result['selection'])
        self.assertEqual(before, self.snapshot())
        self.assertFalse((self.root / '.trellis/.developer').exists())

    def test_unique_task_recovers_contract_without_a_journal(self):
        name = self.create()
        before = self.snapshot()
        result = hub.resume(self.root, ['api'])
        self.assertEqual(name, result['task'])
        self.assertEqual('hub-start', result['next_skill'])
        self.assertIsNone(result['session'])
        self.assertIn('api contract', [d['content'] for d in result['context']['documents']])
        self.assertEqual(before, self.snapshot())

    def test_ambiguous_tasks_are_not_selected_by_recency(self):
        first = self.create('first-chat')
        second = self.create('second-chat')
        before = self.snapshot()
        result = hub.resume(self.root, ['api'])
        self.assertEqual('ambiguous', result['selection'])
        self.assertEqual({first, second}, {c['task'] for c in result['candidates']})
        self.assertNotIn('task', result)
        self.assertEqual(before, self.snapshot())

    def test_discovery_filters_other_members_projects_and_completed_tasks(self):
        name = self.create('mine')
        other = self.create('other-member')
        path = self.root / other / 'task.json'
        data = hub.read_json(path)
        data.update(creator='another-member', assignee='another-member')
        hub.save(path, data)
        self.create('other-project', ['web'])
        done = self.create('already-completed')
        path = self.root / done / 'task.json'
        data = hub.read_json(path)
        data['status'] = 'completed'
        hub.save(path, data)
        self.assertEqual(name, hub.resume(self.root, ['api'])['task'])

    def test_explicit_task_cannot_expand_the_selected_projects(self):
        name = self.create(selected=['api', 'web'])
        before = self.snapshot()
        with self.assertRaises(ValueError):
            hub.resume(self.root, ['api'], name)
        self.assertEqual(before, self.snapshot())

    def test_record_initializes_journal_and_preserves_task_status(self):
        name = self.create()
        hub.transition(self.root, name, 'in_progress')
        before = hub.read_json(self.root / name / 'task.json')
        result = hub.record(self.root, name, 'Implementation done; runtime not-run.', 'Run the existing tests.')
        self.assertEqual('in_progress', result['status'])
        self.assertIn('runtime not-run', result['session']['content'])
        self.assertNotIn('**Completed**', result['session']['content'])
        self.assertFalse((self.root / '.git').exists())
        self.assertFalse((self.root / '.trellis/.current-task').exists())
        self.assertTrue((self.root / '.trellis/.developer').is_file())
        self.assertTrue((Path(self.root / result['session']['file']).parent / 'index.md').is_file())
        after = hub.read_json(self.root / name / 'task.json')
        self.assertEqual(before['status'], after['status'])
        self.assertEqual(before['hub']['verification'], after['hub']['verification'])

    def test_resume_loads_only_the_selected_chat_entry(self):
        first, second = self.create('first-chat'), self.create('second-chat')
        hub.record(self.root, first, 'First chat evidence.', 'First next action.')
        hub.record(self.root, second, 'Second chat evidence.', 'Second next action.')
        before = self.snapshot()
        result = hub.resume(self.root, ['api'], first)
        self.assertIn('First chat evidence.', result['session']['content'])
        self.assertNotIn('Second chat evidence.', result['session']['content'])
        self.assertEqual(before, self.snapshot())

    def test_record_retry_is_idempotent(self):
        name = self.create()
        first = hub.record(self.root, name, 'Same checkpoint.', 'Same next action.')
        before = self.snapshot()
        second = hub.record(self.root, name, 'Same checkpoint.', 'Same next action.')
        self.assertEqual(first, second)
        self.assertEqual(before, self.snapshot())

    def test_existing_member_identity_is_preserved(self):
        name = self.create()
        identity = self.root / '.trellis/.developer'
        identity.write_text('name=' + hub.developer_name(self.root) + '\ninitialized_at=original\n', encoding='utf-8')
        before = identity.read_bytes()
        hub.record(self.root, name, 'Checkpoint.', 'Continue.')
        self.assertEqual(before, identity.read_bytes())

    def test_multiple_checkpoints_recover_the_latest_for_that_task(self):
        name = self.create()
        hub.record(self.root, name, 'Old checkpoint.', 'Old action.')
        hub.record(self.root, name, 'Current checkpoint.', 'Current action.')
        session = hub.resume(self.root, ['api'], name)['session']['content']
        self.assertIn('Current checkpoint.', session)
        self.assertNotIn('Old checkpoint.', session)

    def test_changed_or_cross_task_journal_reference_is_rejected(self):
        first, second = self.create('first-chat'), self.create('second-chat')
        hub.record(self.root, first, 'First checkpoint.', 'Continue first.')
        hub.record(self.root, second, 'Second checkpoint.', 'Continue second.')
        one = hub.read_json(self.root / first / 'task.json')
        two = hub.read_json(self.root / second / 'task.json')
        one['hub']['last_session'] = copy.deepcopy(two['hub']['last_session'])
        hub.save(self.root / first / 'task.json', one)
        with self.assertRaises(ValueError):
            hub.resume(self.root, ['api'], first)
        journal = self.root / two['hub']['last_session']['file']
        journal.write_text(journal.read_text(encoding='utf-8').replace('Second checkpoint.', 'Edited checkpoint.'), encoding='utf-8')
        with self.assertRaises(ValueError):
            hub.resume(self.root, ['api'], second)
        two['hub']['last_session']['sha256'] = None
        hub.save(self.root / second / 'task.json', two)
        with self.assertRaises(ValueError):
            hub.resume(self.root, ['api'], second)

    def test_journal_reference_cannot_read_an_unselected_file(self):
        name = self.create()
        hub.record(self.root, name, 'Checkpoint.', 'Continue.')
        data = hub.read_json(self.root / name / 'task.json')
        data['hub']['last_session']['file'] = 'web/source.js'
        hub.save(self.root / name / 'task.json', data)
        with self.assertRaises(ValueError):
            hub.resume(self.root, ['api'], name)

    def test_invalid_record_input_does_not_initialize_a_journal(self):
        name = self.create()
        before = self.snapshot()
        for summary, action in [('', 'Continue'), ('Summary', ''), ('x' * 16385, 'Continue'),
                                ('## Session 99: reserved', 'Continue'), ('a\x00b', 'Continue')]:
            with self.subTest(summary=summary[:30]):
                with self.assertRaises(ValueError):
                    hub.record(self.root, name, summary, action)
        self.assertEqual(before, self.snapshot())

    def test_invalid_member_identity_cannot_write_outside_workspace(self):
        name = self.create()
        before = self.snapshot()
        with mock.patch.dict(os.environ, {'TRELLIS_DEVELOPER': '../outside'}):
            with self.assertRaises(ValueError):
                hub.record(self.root, name, 'Summary', 'Continue')
        self.assertEqual(before, self.snapshot())

    def test_active_journal_writer_is_not_overwritten(self):
        name = self.create()
        hub.record(self.root, name, 'Checkpoint.', 'Continue.')
        folder = self.root / '.trellis/workspace' / hub.developer_name(self.root)
        lock = folder / '.record.lock'
        lock.write_text('other writer', encoding='utf-8')
        before = self.snapshot()
        with self.assertRaises(ValueError):
            hub.record(self.root, name, 'New checkpoint.', 'Continue new work.')
        self.assertEqual(before, self.snapshot())

    def test_recording_does_not_invalidate_current_verification(self):
        name = self.create()
        self.ready(name)
        facts, _ = self.facts(name)
        hub.verify(self.root, name, facts, ['api/source.py'])
        hub.transition(self.root, name, 'completed')
        hub.record(self.root, name, 'Passed scoped synthetic checks.', 'No further implementation.')
        self.assertEqual('current', hub.state(self.root, name)['verification']['status'])
        self.assertEqual('hub-finish', hub.resume(self.root, ['api'], name)['next_skill'])

    def test_stale_completed_task_is_routed_to_recheck(self):
        name = self.create()
        self.ready(name)
        facts, _ = self.facts(name)
        hub.verify(self.root, name, facts, ['api/source.py'])
        hub.transition(self.root, name, 'completed')
        (self.root / 'api/source.py').write_text('changed after completion', encoding='utf-8')
        before = self.snapshot()
        result = hub.resume(self.root, ['api'], name)
        self.assertEqual('stale', result['state']['verification']['status'])
        self.assertEqual('hub-check', result['next_skill'])
        self.assertEqual(before, self.snapshot())

    def test_vendored_journal_never_stages_or_commits(self):
        journal = hub.journal_module()
        with mock.patch.object(journal, 'run_git', side_effect=AssertionError('Git mutation is forbidden')):
            self.assertEqual(journal.COMMIT_SKIPPED, journal._auto_commit_workspace(self.root))
        content = journal.generate_session_content(1, 'Paused', [], 'runtime not-run', '2026-10-23',
                                                   '<!-- synthetic -->', tests=['not-run: missing device'])
        self.assertNotIn('[OK]', content)
        self.assertNotIn('**Completed**', content)

    def test_exported_runtime_works_in_a_new_parent_path_with_spaces(self):
        exported = self.root / 'member workspace'
        source = runtime.SCRIPT_ROOT.parents[1]
        for name in ['POLICY.md', 'WORKFLOW.md', 'AGENTS.md', 'CLAUDE.md',
                     '.trellis/workflow.md', 'api/AGENTS.md', 'api/source.py']:
            target = exported / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(self.root / name, target)
        shutil.copytree(runtime.SCRIPT_ROOT, exported / '.trellis/scripts',
                        ignore=shutil.ignore_patterns('__pycache__'))
        for name in ['.agents/tools/workflow.py', '.agents/tools/evidence.py',
                     'workflows/schemas/task-facts.schema.json']:
            target = exported / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source / name, target)

        def invoke(*args):
            command = [sys.executable, '-X', 'utf8', '-B',
                       str(exported / '.trellis/scripts/hub.py'), *args]
            result = subprocess.run(command, cwd=exported, capture_output=True,
                                    text=True, encoding='utf-8', timeout=60,
                                    env=dict(os.environ, TRELLIS_DEVELOPER='portable-member'))
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            return json.loads(result.stdout)

        self.assertEqual(['api'], [p['name'] for p in invoke('workspace')['projects']])
        task = invoke('create', '--project', 'api', '--title', 'Portable task',
                      '--description', 'Verify the distributed runtime', '--slug', 'portable')['task']
        self.assertFalse((exported / '.trellis/.developer').exists())
        self.assertFalse((exported / 'api/.trellis').exists())
        self.assertIn('api contract', [d['content'] for d in invoke('context', task, '--phase', 'implement')['documents']])
        invoke('record', task, '--summary', 'Portable checkpoint; runtime not-run.',
               '--next-action', 'Continue this portable task.')
        restored = invoke('resume', '--project', 'api')
        self.assertEqual(task, restored['task'])
        self.assertIn('Portable checkpoint', restored['session']['content'])
        self.assertFalse((exported / '.trellis/.current-task').exists())

    def test_framework_task_can_verify_distribution_files_with_business_scope_preserved(self):
        business = self.create('business')
        framework = self.create('framework', ['.'])
        task_dir, framework_data = hub.task_at(self.root, framework)
        business_dir, business_data = hub.task_at(self.root, business)
        for name in ['.trellis/config.yaml', '.trellis/SOURCE.md', '.trellis/upstream-manifest.json',
                     '.claude/skills/demo/SKILL.md', '.agent/skills/demo/SKILL.md']:
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text('synthetic distribution input', encoding='utf-8')
            self.assertEqual(path, hub.scoped_path(self.root, framework_data, name, task_dir))
            with self.assertRaises(ValueError):
                hub.scoped_path(self.root, business_data, name, business_dir)
        with self.assertRaises(ValueError):
            hub.scoped_path(self.root, framework_data, 'web/source.js', task_dir)


if __name__ == '__main__':
    unittest.main()
