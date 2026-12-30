"""Exercise the public commands with synthetic, isolated evidence."""
from contextlib import redirect_stdout
import copy
import gzip
import importlib.util
import io
import json
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

TOOLS = Path(__file__).resolve().parents[1]
SKILLS = TOOLS.parent / 'skills'
BUG = SKILLS / 'workspace-bug-diagnosis/scripts'
PIXELS = SKILLS / 'verification-skill-builder/scripts/compare_pixels.py'
TRIALS = SKILLS / 'workflow-debug/scripts/compare_trials.py'


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def save(self, name, data):
        path = self.root / name
        path.write_text(json.dumps(data), encoding='utf-8')
        return path

    def cli(self, script, *args, code=0):
        # Keep the release entry point out of process. Repeated data cases use the same CLI in process.
        argv = [str(script), *map(str, args)]
        if script == TOOLS / 'eval_skills.py':
            result = subprocess.run([sys.executable, '-B', '-X', 'utf8', *argv], cwd=self.root,
                                    capture_output=True, encoding='utf-8', timeout=60)
            self.assertEqual(code, result.returncode, result.stdout + result.stderr)
            return json.loads(result.stdout)
        output = io.StringIO()
        with patch.object(sys, 'argv', argv), redirect_stdout(output), self.assertRaises(SystemExit) as exit_info:
            runpy.run_path(str(script), run_name='__main__')
        self.assertEqual(code, exit_info.exception.code, output.getvalue())
        return json.loads(output.getvalue())

    def trial_plan(self):
        tasks = []
        for name, expected in [('branch', ['source-only']), ('unrelated', [])]:
            runs = {}
            for arm in 'ABC':
                observed = ['wrong'] if name == 'branch' and arm == 'A' else expected
                record = dict(status='completed', context='same ref/model/input', observed=observed)
                runs[arm] = self.save(f'{name}-{arm}.json', record).name
            tasks.append(dict(id=name, expected=expected, runs=runs))
        return self.save('plan.json', {'tasks': tasks})

    def test_release_entry_and_installed_skill_score_the_same_artifacts(self):
        plan = self.trial_plan()
        report = self.cli(TOOLS / 'eval_skills.py', '--trials', plan)
        self.assertEqual(report, self.cli(TRIALS, plan))
        self.assertEqual('matched', report['status'])
        self.assertEqual(1, report['arms']['A']['missed'])
        self.assertEqual(1, report['arms']['A']['extra'])
        self.assertEqual(2, report['arms']['C']['matched'])
        self.assertIsNone(report['arms']['C']['tokens'])
        path = self.root / 'unrelated-C.json'
        record = json.loads(path.read_text())
        self.save(path, dict(record, observed=['unexpected invocation']))
        rejected = self.cli(TRIALS, plan, code=1)
        self.assertEqual('mismatch', rejected['status'])
        self.assertEqual(['unexpected invocation'], rejected['tasks'][1]['runs']['C']['extra'])

    def test_ab_checks_preregistered_conditions_and_costs(self):
        plan = self.trial_plan()
        task = json.loads(plan.read_text())['tasks'][0]
        del task['runs']['C']
        for arm, name in task['runs'].items():
            record = json.loads((self.root / name).read_text())
            self.save(name, dict(record, tokens=123, seconds=1.5, corrections=int(arm == 'A')))
        task['context'] = 'same ref/model/input'
        report = self.cli(TRIALS, self.save(plan, dict(tasks=[task])))
        self.assertEqual('B', report['candidate'])
        self.assertEqual(123, report['arms']['A']['tokens'])
        self.assertEqual(0, report['arms']['B']['corrections'])
        task['context'] = 'different planned version'
        self.assertIn('error', self.cli(TRIALS, self.save(plan, dict(tasks=[task])), code=2))

    def test_missing_changed_or_reused_evidence_never_passes(self):
        plan = self.trial_plan()
        path = self.root / 'branch-C.json'
        record = json.loads(path.read_text())
        for change in [dict(status='blocked'), dict(context='different'), dict(observed=['same', 'same']),
                       dict(tokens=True), dict(observed=None)]:
            with self.subTest(change=change):
                self.save(path, dict(record, **change))
                self.assertIn('error', self.cli(TRIALS, plan, code=2))
        path.unlink()
        self.assertIn('error', self.cli(TRIALS, plan, code=2))
        data = json.loads(plan.read_text())
        for bad_path in ['branch-A.json', '../outside.json']:
            data['tasks'][0]['runs']['C'] = bad_path
            self.assertIn('error', self.cli(TRIALS, self.save(plan, data), code=2))

    def test_paired_benchmark_rejects_partial_or_invalid_work(self):
        script = BUG / 'compare_benchmark.py'
        samples = [dict(arm=arm, ms=ms + i, units=100, result='rows-v1', errors=0)
                   for i in range(5) for arm, ms in [('A', 98), ('B', 78)]]
        data = dict(expected=dict(units=100, result='rows-v1'), samples=samples)
        result = self.cli(script, self.save('bench.json', data))
        self.assertEqual('lower', result['status'])
        self.assertEqual(20, result['reduction_pct'])
        self.assertEqual([98, 102], result['A']['range_ms'])
        for change in [dict(units=99), dict(errors=1), dict(result='missing column'),
                       dict(ms=True), dict(ms=float('nan')), dict(arm='A')]:
            with self.subTest(change=change):
                bad = copy.deepcopy(data)
                bad['samples'][1].update(change)
                self.assertIn('error', self.cli(script, self.save('bench.json', bad), code=2))
        self.assertIn('error', self.cli(script, self.save('short.json', dict(data, samples=samples[:4])), code=2))
        samples[1]['ms'] = 101
        noisy = self.cli(script, self.save('noisy.json', data), code=1)
        self.assertEqual('inconclusive', noisy['status'])
        for i, sample in enumerate(samples[1::2]):
            sample['ms'] = 133 + i
        slower = self.cli(script, self.save('slower.json', data), code=1)
        self.assertEqual('higher', slower['status'])
        self.assertEqual(-35, slower['reduction_pct'])

    def test_profile_counts_self_samples_and_does_not_invent_locations(self):
        script = BUG / 'profile_hotspots.py'
        nodes = [dict(id=1, callFrame=dict(functionName='(root)'), children=[2, 3]),
                 dict(id=2, callFrame=dict(functionName='slow', url='file:///app.js', lineNumber=7)),
                 dict(id=3, callFrame=dict(functionName='unknown', lineNumber=-1))]
        data = dict(nodes=nodes, samples=[2, 3, 2, 2])
        path = self.root / 'trace.cpuprofile.gz'
        path.write_bytes(gzip.compress(json.dumps(data).encode()))
        before = path.read_bytes()
        result = self.cli(script, path)
        self.assertEqual(4, result['samples'])
        hot, unresolved = result['hotspots']
        self.assertEqual((3, 8, ['(root)', 'slow']), (hot['self_samples'], hot['line'], hot['stack']))
        self.assertIsNone(unresolved['line'])
        self.assertEqual(before, path.read_bytes())
        nodes[1]['callFrame']['url'] = 'https://name:private@example.org/path/app.js?key=private'
        filtered = self.cli(script, self.save('redact.json', data))
        self.assertEqual('app.js', filtered['hotspots'][0]['file'])
        self.assertNotIn('private', json.dumps(filtered))
        for samples in [[], [9], [True]]:
            bad = self.save('broken.json', dict(data, samples=samples))
            self.assertIn('error', self.cli(script, bad, code=2))
        nodes[1]['children'] = [1]
        self.assertIn('error', self.cli(script, self.save('loop.json', data), code=2))
        path.write_bytes(before[:20])
        self.assertIn('error', self.cli(script, path, code=2))

    @unittest.skipUnless(shutil.which('node'), 'Node required to capture an isolated CPU profile')
    def test_real_node_profile(self):
        fixture = self.root / 'fixture.js'
        fixture.write_text('function busyLoop() { const end = Date.now()+180; while(Date.now()<end){} }\nbusyLoop();')
        subprocess.run(['node', '--cpu-prof', '--cpu-prof-name=fixture.cpuprofile', fixture.name],
                       cwd=self.root, capture_output=True, check=True, timeout=30)
        report = self.cli(BUG / 'profile_hotspots.py', self.root / 'fixture.cpuprofile')
        self.assertTrue(any(h['function'] == 'busyLoop' and h['line'] == 1 for h in report['hotspots']))

    @unittest.skipUnless(importlib.util.find_spec('PIL'), 'Pillow required for PNG checks')
    def test_pixel_difference_includes_color_alpha_and_size(self):
        from PIL import Image
        base = self.root / 'base.png'
        current = self.root / 'current.png'
        with Image.new('RGBA', (6, 4), 'white') as sample:
            sample.save(base)
            original = base.read_bytes()
            sample.save(current, compress_level=0)
            self.assertEqual(0, self.cli(PIXELS, base, current)['different_pixels'])
            sample.putpixel((1, 2), (10, 255, 255, 255))
            sample.putpixel((4, 3), (255, 255, 255, 0))
            sample.save(current)
            report = self.cli(PIXELS, base, current, code=1)
            self.assertEqual(2, report['different_pixels'])
            self.assertEqual([1, 2, 5, 4], report['bbox'])
            sample.crop((0, 0, 5, 4)).save(current)
            self.assertEqual('size_mismatch', self.cli(PIXELS, base, current, code=1)['status'])
        self.assertIn('error', self.cli(PIXELS, base, base, code=2))
        current.write_bytes(b'not a png')
        self.assertIn('error', self.cli(PIXELS, base, current, code=2))
        self.assertEqual(original, base.read_bytes())
