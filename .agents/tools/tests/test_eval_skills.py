"""Unit tests for .agents/tools/eval_skills.py and maintain.py v2.0 checks."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

TOOLS_DIR = Path(__file__).resolve().parents[1]
ROOT = TOOLS_DIR.parents[1]

EVAL_SPEC = importlib.util.spec_from_file_location('eval_skills', TOOLS_DIR / 'eval_skills.py')
eval_skills = importlib.util.module_from_spec(EVAL_SPEC)
EVAL_SPEC.loader.exec_module(eval_skills)

MAINT_SPEC = importlib.util.spec_from_file_location('maintain', TOOLS_DIR / 'maintain.py')
maintain = importlib.util.module_from_spec(MAINT_SPEC)
MAINT_SPEC.loader.exec_module(maintain)


class SkillEvalAndMaintenanceV2Tests(unittest.TestCase):
    def test_live_repo_skill_eval_passes_with_expected_manual_policy(self):
        report = eval_skills.evaluate_skills(ROOT)
        self.assertTrue(report['ok'], msg=report['errors'])
        self.assertEqual(12, report['total_skills'])
        # 4 hub-* stage skills + workflow-debug are manual-only in v2.0
        for manual in ('hub-start', 'hub-before-dev', 'hub-check', 'hub-finish', 'workflow-debug'):
            self.assertIn(manual, report['manual_only_skills'])
        self.assertEqual(7, len(report['auto_invocable_skills']))

    def test_eval_catches_missing_anti_trigger_and_wrong_invocation_flag(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            skill = root / '.agents/skills/demo/SKILL.md'
            skill.parent.mkdir(parents=True)
            skill.write_text('---\nname: demo\ndescription: "Run demo task."\n---\nBody\n', encoding='utf-8')
            cases = root / 'cases.json'
            cases.write_text(json.dumps({
                'skills': [{
                    'name': 'demo',
                    'disable_model_invocation': True,
                    'must_mention': ['demo'],
                    'anti_trigger_markers': ['do not use for chat'],
                }]
            }), encoding='utf-8')
            report = eval_skills.evaluate_skills(root, cases)
            self.assertFalse(report['ok'])
            self.assertTrue(any('disable-model-invocation' in e for e in report['errors']))
            self.assertTrue(any('anti-trigger' in e for e in report['errors']))

    def test_maintain_catches_stale_script_reference_and_syncs_extra_clients(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'POLICY.md').write_text('# Policy\n', encoding='utf-8')
            (root / 'WORKFLOW.md').write_text('# Workflow\n', encoding='utf-8')
            (root / 'AGENTS.md').write_text('Run `.agents/tools/missing_script.py`.\n', encoding='utf-8')
            skill = root / '.agents/skills/demo/SKILL.md'
            skill.parent.mkdir(parents=True)
            skill.write_text('---\nname: demo\ndescription: test\n---\nBody\n', encoding='utf-8')

            maintain.sync(root, write=True, extra_clients=('cursor', 'copilot'))
            self.assertTrue((root / '.cursor/rules/ai-dev-hub.mdc').is_file())
            self.assertTrue((root / '.github/copilot-instructions.md').is_file())

            check_res = maintain.check(root)
            self.assertFalse(check_res['ok'])
            self.assertTrue(any('stale script reference' in e for e in check_res['errors']))



    def test_maintain_enforces_agents_line_budget_and_codex_manual_policy(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'POLICY.md').write_text('# Policy\n', encoding='utf-8')
            (root / 'WORKFLOW.md').write_text('# Workflow\n', encoding='utf-8')
            (root / 'AGENTS.md').write_text('\n'.join(f'line {i}' for i in range(85)) + '\n', encoding='utf-8')
            skill = root / '.agents/skills/manual-demo/SKILL.md'
            skill.parent.mkdir(parents=True)
            skill.write_text('---\nname: manual-demo\ndisable-model-invocation: true\ndescription: test\n---\nBody\n', encoding='utf-8')
            oy = skill.parent / 'agents/openai.yaml'
            oy.parent.mkdir(parents=True)
            oy.write_text('policy:\n  allow_implicit_invocation: true\n', encoding='utf-8')
            maintain.sync(root, write=True)
            check_res = maintain.check(root)
            self.assertFalse(check_res['ok'])
            self.assertTrue(any('exceeds hard line budget' in e for e in check_res['errors']))
            self.assertTrue(any('allow_implicit_invocation: false' in e for e in check_res['errors']))


if __name__ == '__main__':
    unittest.main()
