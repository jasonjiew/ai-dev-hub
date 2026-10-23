"""Exercise interpreter failure and argument handling through the real shell."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


SHELL = shutil.which('pwsh') or shutil.which('powershell')
LAUNCHER = Path(__file__).resolve().parents[1] / 'run-python.ps1'


@unittest.skipUnless(SHELL, 'PowerShell is needed for the optional Windows launcher')
class PythonLauncherTests(unittest.TestCase):
    def run_launcher(self, *arguments, env=None):
        return subprocess.run([SHELL, '-NoProfile', '-File', str(LAUNCHER), *arguments],
                              capture_output=True, text=True, encoding='utf-8',
                              env=env, timeout=20)

    def test_existing_host_runtime_accepts_arguments_with_spaces(self):
        result = self.run_launcher('-Interpreter', sys.executable, '-B', '-c',
                                   'import json,sys; print(json.dumps(sys.argv[1:]))',
                                   'parent directory with spaces', 'value')
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual(['parent directory with spaces', 'value'], json.loads(result.stdout))

    def test_child_failure_exit_code_is_preserved(self):
        result = self.run_launcher('-Interpreter', sys.executable, '-c',
                                   'import sys; sys.exit(7)')
        self.assertEqual(7, result.returncode, result.stdout + result.stderr)

    def test_missing_explicit_interpreter_leaves_target_untouched(self):
        with tempfile.TemporaryDirectory() as directory:
            marker = Path(directory) / 'must-not-exist.txt'
            result = self.run_launcher('-Interpreter', str(Path(directory) / 'missing.exe'),
                                       '-c', f'from pathlib import Path; Path({str(marker)!r}).touch()')
            self.assertEqual(3, result.returncode, result.stdout + result.stderr)
            self.assertEqual('blocked', json.loads(result.stdout)['status'])
            self.assertFalse(marker.exists())

    def test_broken_runtime_does_not_run_task_arguments(self):
        with tempfile.TemporaryDirectory() as directory:
            broken = Path(directory) / 'broken python.cmd'
            broken.write_text('@exit /b 1\n', encoding='ascii')
            result = self.run_launcher('-Interpreter', str(broken), '-c', 'raise SystemExit(0)')
            self.assertEqual(3, result.returncode, result.stdout + result.stderr)
            self.assertTrue(json.loads(result.stdout)['manual_context_available'])

    def test_no_path_runtime_returns_manual_fallback(self):
        result = self.run_launcher(env=dict(os.environ, PATH=str(Path(SHELL).parent)))
        self.assertEqual(3, result.returncode, result.stdout + result.stderr)
        self.assertEqual('blocked', json.loads(result.stdout)['status'])


if __name__ == '__main__':
    unittest.main()
