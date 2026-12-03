"""Unit tests for .agents/tools/detect.py."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

SPEC = importlib.util.spec_from_file_location('detect', Path(__file__).resolve().parents[1] / 'detect.py')
detect = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(detect)


class DetectTests(unittest.TestCase):
    def _make_root(self, folder: str) -> Path:
        root = Path(folder)
        stacks = root / 'workflows/stacks'
        stacks.mkdir(parents=True)
        for name in ('java-cloud', 'java-legacy', 'web', 'android', 'dotnet-desktop', 'ios'):
            (stacks / f'{name}.md').write_text(f'# {name}\n', encoding='utf-8')
        return root

    def test_detects_java_cloud_and_safeguard_clues(self):
        with tempfile.TemporaryDirectory() as folder:
            root = self._make_root(folder)
            proj = root / 'orders-api'
            (proj / 'src/main/java/com/acme/security').mkdir(parents=True)
            (proj / 'pom.xml').write_text(
                '<project><properties><java.version>17</java.version></properties>'
                '<dependencies><dependency><artifactId>spring-boot-starter-web</artifactId></dependency></dependencies></project>',
                encoding='utf-8',
            )
            (proj / 'src/main/java/com/acme/security/JwtAuthFilter.java').write_text('class JwtAuthFilter {}', encoding='utf-8')
            (proj / '.env').write_text('SECRET=123', encoding='utf-8')

            info = detect.detect_project(root, 'orders-api')
            self.assertEqual(['java-cloud'], info['stacks'])
            self.assertEqual(['workflows/stacks/java-cloud.md'], info['stack_docs'])
            self.assertEqual('mvn test', info['commands']['test'])
            self.assertIn('src/main/java/com/acme/security/JwtAuthFilter.java', info['safeguard_clues'])
            self.assertFalse(any('.env' in s for s in info['safeguard_clues']))

            tpl = detect.render_project_agents_template(info)
            self.assertIn('# AGENTS.md — orders-api', tpl)
            self.assertIn('JwtAuthFilter.java', tpl)

    def test_detects_java_legacy_war_and_web_package_scripts(self):
        with tempfile.TemporaryDirectory() as folder:
            root = self._make_root(folder)
            legacy = root / 'legacy-his'
            (legacy / 'src/main/webapp/WEB-INF').mkdir(parents=True)
            (legacy / 'pom.xml').write_text('<project><packaging>war</packaging></project>', encoding='utf-8')
            (legacy / 'src/main/webapp/WEB-INF/web.xml').write_text('<web-app/>', encoding='utf-8')
            self.assertEqual(['java-legacy'], detect.detect_project(root, 'legacy-his')['stacks'])

            web = root / 'portal-web'
            web.mkdir()
            (web / 'package.json').write_text(json.dumps({
                'dependencies': {'vue': '^3.4.0'},
                'scripts': {'build': 'vite build', 'test': 'vitest run', 'lint': 'eslint .'},
            }), encoding='utf-8')
            web_info = detect.detect_project(root, 'portal-web')
            self.assertEqual(['web'], web_info['stacks'])
            self.assertEqual('npm run test', web_info['commands']['test'])
            self.assertEqual('npm run lint', web_info['commands']['lint'])

    def test_detects_android_dotnet_and_ios(self):
        with tempfile.TemporaryDirectory() as folder:
            root = self._make_root(folder)
            and_dir = root / 'mobile-and'
            (and_dir / 'app/src/main').mkdir(parents=True)
            (and_dir / 'build.gradle').write_text('plugins { id "com.android.application" }', encoding='utf-8')
            (and_dir / 'app/src/main/AndroidManifest.xml').write_text('<manifest/>', encoding='utf-8')
            self.assertEqual(['android'], detect.detect_project(root, 'mobile-and')['stacks'])

            net_dir = root / 'pc-client'
            net_dir.mkdir()
            (net_dir / 'App.csproj').write_text('<Project Sdk="Microsoft.NET.Sdk"/>', encoding='utf-8')
            self.assertEqual(['dotnet-desktop'], detect.detect_project(root, 'pc-client')['stacks'])

            ios_dir = root / 'mobile-ios'
            ios_dir.mkdir()
            (ios_dir / 'Podfile').write_text('platform :ios, "15.0"', encoding='utf-8')
            self.assertEqual(['ios'], detect.detect_project(root, 'mobile-ios')['stacks'])

    def test_path_escape_and_missing_project_fail_closed(self):
        with tempfile.TemporaryDirectory() as folder:
            root = self._make_root(folder)
            with self.assertRaises(ValueError):
                detect.detect_project(root, '../outside')
            with self.assertRaises(ValueError):
                detect.detect_project(root, 'nonexistent')


if __name__ == '__main__':
    unittest.main()
