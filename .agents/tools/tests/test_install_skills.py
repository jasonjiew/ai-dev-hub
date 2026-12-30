"""All installation tests use isolated homes and synthetic or read-only sources."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location('install_skills', Path(__file__).resolve().parents[1] / 'install_skills.py')
tool = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(tool)


class InstallTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.source = self.home / 'release' / 'skills'
        self.sample = self.source / 'demo'
        self.sample.mkdir(parents=True)
        (self.sample / 'SKILL.md').write_text('version one')
        self.copy = self.home / '.agents/skills/demo'
        self.state = self.home / '.ai-dev-hub/codex'
        self.manifest = self.state / 'manifest.json'
        self.log = io.StringIO()
        output = contextlib.redirect_stdout(self.log)
        output.__enter__()
        self.addCleanup(output.__exit__, None, None, None)

    def manage(self, action, **kwargs):
        return tool.manage(action, 'codex', home=self.home, source=self.source, **kwargs)

    def test_real_release_cli_all_and_single_client_uninstall(self):
        with patch.object(Path, 'home', return_value=self.home):
            self.assertEqual(1, tool.main(['check', 'codex']))
            self.assertFalse(self.state.exists())
            self.assertEqual(0, tool.main(['install', 'all']))
            self.assertEqual(0, tool.main(['check', 'all']))
            for target in tool.CLIENTS.values():
                self.assertEqual(tool.inventory(tool.SOURCE), tool.inventory(self.home / target / 'skills'))
            self.assertEqual(0, tool.main(['uninstall', 'codex']))
            self.assertEqual([], list(self.copy.parent.iterdir()))
            self.assertEqual(0, tool.main(['check', 'gemini']))
            self.assertEqual(0, tool.main(['check', 'claude']))

    def test_legacy_conflict_requires_opt_in_and_backs_up(self):
        self.copy.mkdir(parents=True)
        personal = self.copy / 'mine.txt'
        personal.write_text('custom')
        other = self.home / '.claude/skills/demo/SKILL.md'
        other.parent.mkdir(parents=True)
        other.write_text('personal')
        self.assertFalse(self.manage('install'))
        self.assertTrue(self.manage('uninstall'))
        self.assertEqual('custom', personal.read_text())
        self.assertTrue(self.manage('install', replace=True))
        self.assertFalse(personal.exists())
        self.assertEqual('custom', next(self.state.glob('backups/*/demo/mine.txt')).read_text())
        self.assertTrue(self.manage('uninstall'))
        self.assertEqual('personal', other.read_text())

    def test_drift_is_detected_and_preserved(self):
        self.assertTrue(self.manage('install'))
        untracked = self.copy.parent / 'other'
        untracked.mkdir()
        (self.copy / 'extra').touch()
        for action in ['check', 'install', 'uninstall']:
            self.assertFalse(self.manage(action))
            self.assertTrue((self.copy / 'extra').exists())
        self.assertIn('extra: extra', self.log.getvalue())
        (self.copy / 'extra').unlink()
        (self.copy / 'SKILL.md').write_text('edited')
        self.assertFalse(self.manage('uninstall'))
        self.assertTrue(self.manage('install', replace=True))
        self.assertTrue(self.manage('check'))
        self.assertTrue(untracked.is_dir())

    def test_bad_or_overlapping_source_never_retires_a_valid_copy(self):
        self.manage('install')
        before = self.manifest.read_bytes()
        for source in (self.copy.parent, self.home, self.state / 'empty'):
            source.mkdir(exist_ok=True)
            with self.assertRaises(ValueError):
                tool.manage('install', 'codex', home=self.home, source=source, replace=True)
        self.assertEqual(before, self.manifest.read_bytes())
        self.assertTrue(self.manage('check'))

    def test_update_removes_obsolete_files_and_retired_skills(self):
        (self.sample / 'obsolete').touch()
        self.manage('install')
        self.assertTrue(self.manage('install'))
        self.assertFalse((self.state / 'backups').exists())
        (self.sample / 'obsolete').unlink()
        self.assertFalse(self.manage('check'))
        self.assertTrue(self.manage('install'))
        self.assertFalse((self.copy / 'obsolete').exists())
        self.sample.rename(self.source / 'renamed')
        self.assertTrue(self.manage('install'))
        self.assertFalse(self.copy.exists())
        self.assertTrue(self.manage('check'))

    def test_cannot_redirect_uninstall_through_manifest(self):
        self.manage('install')
        data = json.loads(self.manifest.read_text())
        data['skills']['../../../other'] = data['skills'].pop('demo')
        self.manifest.write_text(json.dumps(data))
        with self.assertRaises(ValueError):
            self.manage('uninstall')
        self.assertTrue(self.copy.exists())

    def test_manifest_write_failure_restores_previous_copy(self):
        self.manage('install')
        before = self.manifest.read_bytes()
        (self.sample / 'SKILL.md').write_text('version two')
        with patch.object(Path, 'replace', side_effect=PermissionError('fixture')):
            with self.assertRaises(PermissionError):
                self.manage('install')
        self.assertEqual(before, self.manifest.read_bytes())
        self.assertEqual('version one', (self.copy / 'SKILL.md').read_text())

    def test_links_are_rejected_even_on_replace(self):
        self.copy.parent.mkdir(parents=True)
        try:
            self.copy.symlink_to(self.sample, target_is_directory=True)
        except OSError:
            # Windows without symlink privileges: exercise the junction attribute check.
            import stat
            from types import SimpleNamespace
            with patch.object(Path, 'lstat', return_value=SimpleNamespace(
                    st_mode=stat.S_IFDIR, st_file_attributes=stat.FILE_ATTRIBUTE_REPARSE_POINT)):
                with self.assertRaises(ValueError):
                    tool.reject_link(self.copy)
            return
        with self.assertRaises(ValueError):
            self.manage('install', replace=True)
        self.assertEqual('version one', (self.sample / 'SKILL.md').read_text())
