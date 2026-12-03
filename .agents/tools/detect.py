"""Read-only deterministic project stack, command, and safeguard detector.

Python standard library only. Never executes project commands, reads credentials,
or modifies repository files.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
FORMAT_VERSION = 1
MAX_SCAN_FILES = 1200
MAX_SCAN_DEPTH = 8
IGNORED_DIRS = frozenset({
    '.git', 'node_modules', 'target', 'build', 'dist', 'out', 'bin', 'obj',
    '.gradle', '.idea', '.vscode', '__pycache__', '.venv', 'venv', 'Pods',
    '.next', '.nuxt', 'coverage',
})
SAFEGUARD_RE = re.compile(
    r'(auth|security|guard|validator|validate|sanitiz|permission|rbac|acl|csrf|jwt|token|interceptor|filter)',
    re.I,
)
SENSITIVE_NAMES = frozenset({'.env', '.git/config', 'id_rsa', 'id_ed25519'})
SENSITIVE_SUFFIXES = frozenset({'.pem', '.key', '.p12', '.pfx', '.jks', '.keystore'})


def _is_sensitive(path: Path) -> bool:
    name = path.name.lower()
    if name in SENSITIVE_NAMES or name.startswith('.env.'):
        return True
    return path.suffix.lower() in SENSITIVE_SUFFIXES


def _resolve_project(root: Path, project_name: str) -> Path:
    root = root.resolve()
    if not project_name or project_name.strip() != project_name:
        raise ValueError('Project name must be a non-empty relative path')
    candidate = Path(project_name)
    if candidate.is_absolute() or '..' in candidate.parts:
        raise ValueError('Project path must stay inside the workspace root')
    resolved = (root / candidate).resolve()
    if resolved != root and root not in resolved.parents:
        raise ValueError('Project path escapes workspace root')
    if not resolved.is_dir():
        raise ValueError('Project directory does not exist: ' + project_name)
    return resolved


def _read_text_safe(path: Path, max_bytes: int = 262144) -> str:
    if not path.is_file() or _is_sensitive(path):
        return ''
    if path.stat().st_size > max_bytes:
        return path.read_bytes()[:max_bytes].decode('utf-8-sig', errors='ignore')
    return path.read_text(encoding='utf-8-sig', errors='ignore')


def _walk_bounded(project: Path):
    """Yield (relative_path, full_path) up to MAX_SCAN_DEPTH and MAX_SCAN_FILES."""
    count = 0
    stack = [(project, 0)]
    while stack and count < MAX_SCAN_FILES:
        current, depth = stack.pop()
        try:
            entries = sorted(current.iterdir(), key=lambda p: p.name)
        except OSError:
            continue
        dirs = []
        for entry in entries:
            if entry.is_symlink():
                continue
            if entry.is_dir():
                if entry.name in IGNORED_DIRS or entry.name.startswith('.'):
                    continue
                if depth < MAX_SCAN_DEPTH:
                    dirs.append((entry, depth + 1))
            elif entry.is_file():
                if _is_sensitive(entry):
                    continue
                count += 1
                yield entry.relative_to(project), entry
                if count >= MAX_SCAN_FILES:
                    break
        for item in reversed(dirs):
            stack.append(item)


def detect_project(root: Path, project_name: str) -> dict:
    project = _resolve_project(root, project_name)
    stacks: list[str] = []
    evidence_signals: list[str] = []
    commands: dict[str, str] = {}
    safeguard_clues: list[str] = []
    entry_files: list[str] = []

    for candidate in ('AGENTS.md', 'CLAUDE.md', 'README.md', 'CONTRIBUTING.md', 'docs/MODULES.md'):
        if (project / candidate).is_file():
            entry_files.append(candidate)

    files = list(_walk_bounded(project))
    rel_map = {rel.as_posix(): full for rel, full in files}
    names = {rel.name for rel, _ in files}

    # 1. Java (Spring Boot/Cloud vs Legacy WAR/Dubbo)
    pom_path = project / 'pom.xml'
    gradle_paths = [project / n for n in ('build.gradle', 'build.gradle.kts') if (project / n).is_file()]
    has_web_xml = any(rel.name == 'web.xml' for rel, _ in files)
    has_android_manifest = any(rel.name == 'AndroidManifest.xml' for rel, _ in files)

    if pom_path.is_file():
        pom = _read_text_safe(pom_path)
        is_war = '<packaging>war</packaging>' in pom.lower() or has_web_xml
        is_dubbo = 'dubbo' in pom.lower()
        is_spring_boot = 'spring-boot' in pom.lower() or 'spring-cloud' in pom.lower()
        java_ver = re.search(r'<java\.version>\s*([^<\s]+)\s*</java\.version>', pom)
        if java_ver:
            evidence_signals.append(f'pom.xml java.version={java_ver.group(1)}')
        if is_war or (is_dubbo and not is_spring_boot):
            stacks.append('java-legacy')
            evidence_signals.append('pom.xml/web.xml (WAR or Dubbo)')
        elif is_spring_boot:
            stacks.append('java-cloud')
            evidence_signals.append('pom.xml (Spring Boot/Cloud)')
        else:
            stacks.append('java-cloud')
            evidence_signals.append('pom.xml (Maven Java)')
        mvn = './mvnw' if (project / 'mvnw').is_file() else 'mvn'
        commands.setdefault('build', f'{mvn} test-compile')
        commands.setdefault('test', f'{mvn} test')

    # 2. Android vs Gradle Java
    if gradle_paths:
        gradle_text = '\n'.join(_read_text_safe(p) for p in gradle_paths)
        is_android = has_android_manifest or 'com.android.' in gradle_text
        if is_android:
            stacks.append('android')
            evidence_signals.append('Gradle + Android plugin/Manifest')
            gradlew = './gradlew' if (project / 'gradlew').is_file() else 'gradle'
            commands.setdefault('build', f'{gradlew} assembleDebug')
            commands.setdefault('test', f'{gradlew} testDebugUnitTest')
        elif 'java-cloud' not in stacks and 'java-legacy' not in stacks:
            stacks.append('java-cloud')
            evidence_signals.append('Gradle Java project')
            gradlew = './gradlew' if (project / 'gradlew').is_file() else 'gradle'
            commands.setdefault('build', f'{gradlew} compileJava')
            commands.setdefault('test', f'{gradlew} test')

    # 3. Web / Vue / uni-app / Node
    pkg_path = project / 'package.json'
    if pkg_path.is_file():
        raw_pkg = _read_text_safe(pkg_path)
        try:
            pkg = json.loads(raw_pkg)
        except json.JSONDecodeError:
            pkg = {}
        deps = {}
        for section in ('dependencies', 'devDependencies'):
            if isinstance(pkg.get(section), dict):
                deps.update(pkg[section])
        scripts = pkg.get('scripts') if isinstance(pkg.get('scripts'), dict) else {}
        web_markers = [k for k in ('vue', '@dcloudio/uni-app', 'react', 'vite', 'webpack', 'nuxt', 'next') if k in deps]
        if web_markers or scripts:
            stacks.append('web')
            detail = ', '.join(f'{k}@{deps[k]}' for k in web_markers[:4]) if web_markers else 'package.json'
            evidence_signals.append(f'package.json ({detail})')
            for key in ('build', 'test', 'lint'):
                if isinstance(scripts.get(key), str) and scripts[key].strip():
                    commands.setdefault(key, f'npm run {key}')

    # 4. .NET Desktop
    csproj_files = [rel.as_posix() for rel, _ in files if rel.suffix.lower() in ('.csproj', '.sln')]
    if csproj_files:
        stacks.append('dotnet-desktop')
        evidence_signals.append(f'.NET project ({csproj_files[0]})')
        commands.setdefault('build', 'dotnet build')
        commands.setdefault('test', 'dotnet test --logger trx')

    # 5. iOS
    has_ios = (
        'Podfile' in names
        or any(p.suffix == '.xcodeproj' or p.suffix == '.xcworkspace' for p in project.iterdir() if p.is_dir())
        or 'Package.swift' in names
    )
    if has_ios:
        stacks.append('ios')
        evidence_signals.append('iOS project (Podfile / xcodeproj / Package.swift)')

    # 6. Security safeguard clues (filename-only scan, zero code execution)
    for rel, _ in files:
        if rel.suffix.lower() in ('.java', '.kt', '.ts', '.tsx', '.js', '.vue', '.cs', '.swift', '.py', '.go'):
            if SAFEGUARD_RE.search(rel.as_posix()):
                safeguard_clues.append(rel.as_posix())
                if len(safeguard_clues) >= 10:
                    break

    # Deduplicate preserving order
    stacks = list(dict.fromkeys(stacks))
    stack_docs = [f'workflows/stacks/{s}.md' for s in stacks if (root / 'workflows/stacks' / f'{s}.md').is_file()]
    top_dirs = sorted([
        p.name + '/' for p in project.iterdir()
        if p.is_dir() and not p.is_symlink() and not p.name.startswith('.') and p.name not in IGNORED_DIRS
    ])[:10]

    return {
        'kind': 'hub-detect',
        'format_version': FORMAT_VERSION,
        'project': project_name,
        'has_git': (project / '.git').exists(),
        'stacks': stacks or ['generic'],
        'stack_docs': stack_docs,
        'signals': evidence_signals,
        'entry_files': entry_files,
        'top_dirs': top_dirs,
        'commands': commands,
        'safeguard_clues': safeguard_clues,
        'meaning': 'Read-only static manifest detection; verify commands in target environment before claiming pass',
    }


def render_project_agents_template(info: dict) -> str:
    cmds = info['commands']
    lines = [
        f"# AGENTS.md — {info['project']}",
        '',
        '> 仅记录 AI 无法直接从代码推断的本仓事实；通用准则与红线见父工作区或全局 `AGENTS.md`。',
        '',
        '## 1. 精确命令',
        f"- 构建：`{cmds.get('build', '<待补充>')}`",
        f"- 单测：`{cmds.get('test', '<待补充>')}`",
        f"- 检查 / Lint：`{cmds.get('lint', '<待补充>')}`",
        '',
        '## 2. 核心目录与栈',
        f"- 探测技术栈：{', '.join(info['stacks'])}",
        f"- 顶层目录：{', '.join(info['top_dirs']) if info['top_dirs'] else '<无>'}",
        '',
        '## 3. 统一安全护栏与特殊坑',
    ]
    if info['safeguard_clues']:
        lines.append('- 疑似安全/鉴权/校验入口（请人工确认）：' + '、'.join(f'`{p}`' for p in info['safeguard_clues'][:5]))
    else:
        lines.append('- 鉴权 / 输入校验统一入口：`<待补充>`')
    lines.append('- 本仓特殊坑：`<例如编码、生成目录、活跃分支>`')
    return '\n'.join(lines) + '\n'


def main(argv=None):
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--project', required=True, help='Relative project directory under workspace root')
    parser.add_argument('--emit-template', action='store_true', help='Print a concise per-repo AGENTS.md draft')
    args = parser.parse_args(argv)
    try:
        info = detect_project(args.root, args.project)
        if args.emit_template:
            print(render_project_agents_template(info))
        else:
            print(json.dumps(info, ensure_ascii=False, indent=2))
        return 0
    except (ValueError, OSError) as exc:
        print(json.dumps({'kind': 'hub-detect', 'format_version': FORMAT_VERSION, 'error': str(exc)}, ensure_ascii=False, indent=2))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
