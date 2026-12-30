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
        self.assertEqual(12, report['total_skills'])
        self.assertEqual(['verification-skill-builder', 'workflow-debug'], report['manual_only_skills'])
        self.assertEqual(10, len(report['auto_invocable_skills']))

    def test_cross_skill_auto_prompt_conflict_is_rejected(self):
        suite = json.loads((ROOT / 'workflows/evals/skill-routing-cases.json').read_text(encoding='utf-8'))
        auto = [case for case in suite['skills'] if not case['disable_model_invocation']]
        auto[1]['positive_prompts'].append(auto[0]['positive_prompts'][0])
        with tempfile.TemporaryDirectory() as folder:
            cases = Path(folder) / 'cases.json'
            cases.write_text(json.dumps(suite), encoding='utf-8')
            result = eval_skills.evaluate_skills(ROOT, cases)
            self.assertFalse(result['ok'])
            self.assertIn('positive prompt also assigned', str(result['errors']))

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

    def test_same_gate_accepts_good_skill_and_rejects_oversize_and_duplicate_case(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            skill = root / '.agents/skills/demo/SKILL.md'
            skill.parent.mkdir(parents=True)
            (skill.parent / 'agents').mkdir()
            (skill.parent / 'agents/openai.yaml').write_text('interface:\n  display_name: demo\n', encoding='utf-8')
            good = '---\nname: demo\ndescription: "Run demo task."\n---\nBody\n'
            skill.write_text(good, encoding='utf-8')
            cases = root / 'cases.json'
            case = {'name': 'demo', 'must_mention': ['demo'],
                    'positive_prompts': ['Run demo'], 'negative_prompts': ['Review code']}
            cases.write_text(json.dumps({'skills': [case]}), encoding='utf-8')
            report = eval_skills.evaluate_skills(root, cases)
            self.assertTrue(report['ok'], msg=report['errors'])

            skill.write_text(good + 'Extra\n' * 100, encoding='utf-8')
            report = eval_skills.evaluate_skills(root, cases)
            self.assertFalse(report['ok'])
            self.assertTrue(any('exceeds 100 lines' in e for e in report['errors']))

            skill.write_text(good, encoding='utf-8')
            cases.write_text(json.dumps({'skills': [case, case]}), encoding='utf-8')
            report = eval_skills.evaluate_skills(root, cases)
            self.assertFalse(report['ok'])
            self.assertTrue(any('duplicate routing case' in e for e in report['errors']))

    def test_link_gate_accepts_internal_links_and_rejects_escaping_or_missing_targets(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            demo = root / '.agents/skills/demo'
            (demo / 'agents').mkdir(parents=True)
            (demo / 'references').mkdir()
            (demo / 'agents/openai.yaml').write_text('interface:\n  display_name: demo\n', encoding='utf-8')
            (root / 'outside.md').write_text('outside\n', encoding='utf-8')
            (demo / 'references/guide.md').write_text('[back](../SKILL.md#top)\n', encoding='utf-8')
            head = '---\nname: demo\ndescription: "Run demo task."\n---\n'
            cases = root / 'cases.json'
            cases.write_text(json.dumps({'skills': [{'name': 'demo', 'must_mention': ['demo'],
                                                     'positive_prompts': ['demo'], 'negative_prompts': ['chat']}]}), encoding='utf-8')

            def errors_for(body):
                (demo / 'SKILL.md').write_text(head + body, encoding='utf-8')
                return eval_skills.evaluate_skills(root, cases)['errors']

            accepted = [
                '[guide](references/guide.md) [web](https://example.com/a) [here](#top)\n',
                '```markdown\n[sample](../../outside.md)\n```\n`[inline](../../outside.md)`\n',
            ]
            for body in accepted:
                self.assertEqual([], errors_for(body), msg=body)

            rejected = {
                '[out](../../../outside.md)\n': 'leaves the skill directory',
                '[out]: ../../../outside.md\n': 'leaves the skill directory',
                '[abs](/etc/hosts)\n': 'leaves the skill directory',
                '[gone](references/missing.md)\n': 'target not found',
                'Read `../../tools/README.md`': 'relative path leaves',
                'read ..\\..\\other\\file.md': 'relative path leaves',
                'read %2e%2e%2fother/readme': 'relative path leaves',
            }
            for body, expected in rejected.items():
                found = errors_for(body)
                self.assertEqual(1, len(found), msg=body)
                self.assertIn(expected, found[0])

    def test_routing_case_integrity_and_invocation_policy(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            skill = root / '.agents/skills/demo'
            (skill / 'agents').mkdir(parents=True)
            meta = skill / 'agents/openai.yaml'
            header = '---\nname: demo\ndescription: Run demo\n'
            auto = 'interface:\n  display_name: Demo\n'
            manual = auto + 'policy:\n  allow_implicit_invocation: false\n'
            case = dict(name='demo', positive_prompts=['run demo'], negative_prompts=['chat'])
            cases = root / 'cases.json'

            def evaluate(yaml=auto, explicit=False, **changes):
                flag = 'disable-model-invocation: true\n' if explicit else ''
                (skill / 'SKILL.md').write_text(header + flag + '---\n', encoding='utf-8')
                meta.write_text(yaml, encoding='utf-8')
                spec = dict(case, disable_model_invocation=explicit, **changes)
                cases.write_text(json.dumps({'skills': [spec]}), encoding='utf-8')
                return eval_skills.evaluate_skills(root, cases)['errors']

            self.assertEqual([], evaluate())
            self.assertEqual([], evaluate(manual, True))
            for invalid in [[], None, 'demo', [' '], ['run demo', 'RUN  Demo']]:
                self.assertIn('positive_prompts', str(evaluate(positive_prompts=invalid)))
            self.assertIn('negative_prompts', str(evaluate(negative_prompts=[])))
            self.assertIn('overlap', str(evaluate(negative_prompts=[' RUN    DEMO '])))
            self.assertIn('allow_implicit_invocation', str(evaluate(manual)))
            self.assertIn('allow_implicit_invocation', str(evaluate(auto, True)))
            for bad in [manual.replace('policy:', 'other:'), manual.replace('false', '"false"'),
                        manual + '  allow_implicit_invocation: true\n', manual + 'policy:\n']:
                self.assertTrue(evaluate(bad, True))
            self.assertEqual([], evaluate(manual.replace('false', 'true')))
            (skill.parent / 'forgotten').mkdir()
            self.assertIn('missing SKILL.md', str(evaluate()))


if __name__ == '__main__':
    unittest.main()
