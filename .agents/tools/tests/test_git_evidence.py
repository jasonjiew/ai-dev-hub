"""Check the published PowerShell tool against independent Git queries."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[2] / 'skills/workspace-change-review/scripts/collect-git-evidence.ps1'
SHELL = shutil.which('pwsh') or shutil.which('powershell')


@unittest.skipUnless(SHELL and shutil.which('git'), 'Git and PowerShell required')
class GitEvidenceTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name) / 'split branches'
        self.root.mkdir()
        self.git('init', '-q')
        self.git('config', 'user.name', 'Fixture')
        self.git('config', 'user.email', 'fixture@example.invalid')
        self.commit('common')
        self.ancestor = self.git('rev-parse', 'HEAD')
        self.git('checkout', '-qb', 'mr-target')
        self.commit('target-only')
        self.git('checkout', '-qb', 'mr-source', self.ancestor)
        self.commit('source-only')

    def git(self, *args):
        return subprocess.check_output(['git', *args], cwd=self.root, text=True).strip()

    def commit(self, name):
        (self.root / name).write_text(name, encoding='utf-8')
        self.git('add', name)
        self.git('-c', 'commit.gpgsign=false', 'commit', '-qm', name)

    def evidence(self, *args):
        return subprocess.run([SHELL, '-NoProfile', '-NonInteractive', '-File', str(SCRIPT),
                               '-RepoPath', str(self.root), *args], capture_output=True)

    def test_clean_tree_still_has_mr_and_endpoints_are_distinct(self):
        self.assertEqual('', self.git('status', '--porcelain'))
        mr = json.loads(self.evidence('-BaseRef', 'mr-target').stdout)
        self.assertEqual(2, mr['schemaVersion'])
        self.assertEqual(self.ancestor, mr['diffBase'])
        self.assertEqual(self.git('rev-parse', 'mr-target'), mr['base'])
        self.assertEqual(['A\tsource-only'], mr['committedBaseToHead'])
        self.assertEqual(self.git('diff', '--name-status', 'mr-target...HEAD').splitlines(),
                         mr['committedBaseToHead'])
        both = json.loads(self.evidence('-BaseRef', 'mr-target', '-Comparison', 'Endpoints').stdout)
        self.assertEqual(both['base'], both['diffBase'])
        self.assertIn('D\ttarget-only', both['committedBaseToHead'])
        self.assertEqual(self.git('diff', '--name-status', 'mr-target', 'HEAD').splitlines(),
                         both['committedBaseToHead'])

    def test_local_changes_stay_separate_and_missing_base_fails(self):
        (self.root / 'new').touch()
        (self.root / 'draft').mkdir()
        (self.root / 'draft/extra').touch()
        (self.root / 'common').write_text('staged', encoding='utf-8')
        self.git('add', 'common')
        (self.root / 'common').write_text('later', encoding='utf-8')
        local = json.loads(self.evidence().stdout)
        self.assertEqual('Local', local['comparison'])
        self.assertIsNone(local['diffBase'])
        self.assertEqual(['M\tcommon'], local['staged'])
        self.assertEqual(['M\tcommon'], local['unstaged'])
        self.assertIn('?? new', local['statusPorcelainV1'])
        self.assertIn('?? draft/extra', local['statusPorcelainV1'])
        self.assertNotEqual(0, self.evidence('-BaseRef', 'missing').returncode)
        self.assertNotEqual(0, self.evidence('-Comparison', 'MergeBase').returncode)
