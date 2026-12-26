"""Unit tests for .agents/tools/eval_skills.py."""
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


class SkillEvalTests(unittest.TestCase):
    def test_live_repo_skill_eval_passes_with_expected_manual_policy(self):
        report = eval_skills.evaluate_skills(ROOT)
        self.assertTrue(report['ok'], msg=report['errors'])
        self.assertEqual(10, report['total_skills'])
        self.assertEqual(['workflow-debug'], report['manual_only_skills'])
        self.assertEqual(9, len(report['auto_invocable_skills']))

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


if __name__ == '__main__':
    unittest.main()
