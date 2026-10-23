"""Read-only, explicitly scoped evidence capture and resume. Standard library only.

Fixed Git queries only; no commands, authorization or approvals from task data.
Receipts are unsigned comparison aids, not proof of execution or completeness.
"""

import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PureWindowsPath
import subprocess
import sys


def sha(data):
    return hashlib.sha256(data).hexdigest()


def local(root, name):
    if not isinstance(name, str) or not name or Path(name).is_absolute() or PureWindowsPath(name).is_absolute() or ':' in name:
        raise ValueError('Use a relative path inside the selected root')
    parts = Path(name.replace('\\', '/')).parts
    if '..' in parts or any(x in name for x in '*?[]$%~'):
        raise ValueError('Path traversal, globs and environment expressions are unsupported')
    p = root.joinpath(*parts)
    # Junctions/symlinks can silently switch scope. Refuse even internal links.
    cursor = root
    for part in parts:
        cursor /= part
        if cursor.is_symlink() or (hasattr(cursor, 'is_junction') and cursor.is_junction()):
            raise ValueError('Linked paths are not evidence inputs')
    if p.resolve() != root and root not in p.resolve().parents:
        raise ValueError('Evidence path escapes the selected root')
    return p


def sensitive(path):
    return any(p.lower() in {'.git', '.ssh', 'node_modules', '__pycache__'} for p in path.parts) or path.name.lower() in {'local.properties', 'credentials.json'} or path.name.lower().startswith('.env') or path.suffix.lower() in {'.pem', '.key', '.pfx', '.p12', '.jks', '.keystore'}


def git(repo, *args):
    env = dict(os.environ, GIT_OPTIONAL_LOCKS='0', GIT_TERMINAL_PROMPT='0')
    result = subprocess.run(['git', '-C', str(repo), '-c', 'core.fsmonitor=false', *args], env=env, capture_output=True, timeout=30)
    if result.returncode:
        raise ValueError('Cannot read selected Git repository metadata')
    return result.stdout


def file_hash(path):
    if not path.exists():
        return None
    if not path.is_file():
        raise ValueError('Expected a regular evidence file')
    before = path.stat()
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    after = path.stat()
    if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
        raise ValueError('Evidence changed while being read')
    return h.hexdigest()


def capture(root, paths, repos=(), labels=None):
    root = Path(root).resolve()
    if not root.is_dir() or not paths:
        raise ValueError('An existing root and at least one explicit path are required')
    scopes = sorted({local(root, p).relative_to(root).as_posix() for p in paths})
    repositories, names = {}, set()
    for name in repos:
        repo = local(root, name)
        name = repo.relative_to(root).as_posix()
        if name in repositories:
            raise ValueError('Duplicate repository')
        top = Path(os.fsdecode(git(repo, 'rev-parse', '--show-toplevel')).strip()).resolve()
        if top != repo.resolve():
            raise ValueError('Each --repo must identify its own Git root')
        selected = [p for p in scopes if local(root, p) == repo or repo in local(root, p).parents]
        if not selected:
            raise ValueError('Each repository needs an explicit --path scope')
        relative = [local(root, p).relative_to(repo).as_posix() for p in selected]
        head = git(repo, 'rev-parse', 'HEAD').decode('ascii').strip()
        index = git(repo, 'ls-files', '--stage', '-z', '--', *relative)
        listed = git(repo, 'ls-files', '--cached', '--others', '--exclude-standard', '-z', '--', *relative)
        for entry in listed.split(b'\0'):
            if entry:
                names.add((repo / os.fsdecode(entry)).relative_to(root).as_posix())
        repositories[name] = {'head': head, 'index_sha256': sha(index)}
    for scope in scopes:
        p = local(root, scope)
        if p.is_dir():
            if not any(p == local(root, r) or local(root, r) in p.parents for r in repositories):
                raise ValueError('Directory scopes require an explicit --repo; use individual files outside Git')
            # Nested repositories/submodules need their own explicit scope, never recurse implicitly.
        else:
            names.add(scope)  # Explicit reports may be ignored by Git.
    files = {}
    for name in sorted(names):
        p = local(root, name)
        if sensitive(Path(name)):
            raise ValueError('Scope contains an excluded or sensitive path; narrow --path')
        files[name] = file_hash(p)
    # Recheck metadata to reject changes during capture rather than saving mixed revisions.
    for name, record in repositories.items():
        repo = local(root, name)
        selected = [local(root, p).relative_to(repo).as_posix() for p in scopes if local(root, p) == repo or repo in local(root, p).parents]
        if git(repo, 'rev-parse', 'HEAD').decode('ascii').strip() != record['head'] or sha(git(repo, 'ls-files', '--stage', '-z', '--', *selected)) != record['index_sha256']:
            raise ValueError('Repository changed during capture')
    return {'kind': 'hub-evidence', 'format_version': 1, 'paths': scopes,
            'repositories': repositories, 'files': files, 'labels': dict(labels or {}),
            'meaning': 'Scoped inputs only; does not establish test execution, expected coverage or human approval'}


def compare(root, receipt, labels=None):
    if not isinstance(receipt, dict) or receipt.get('kind') != 'hub-evidence' or receipt.get('format_version') != 1:
        raise ValueError('Unsupported evidence format')
    for key, typ in [('paths', list), ('repositories', dict), ('files', dict), ('labels', dict)]:
        if not isinstance(receipt.get(key), typ):
            raise ValueError('Malformed evidence receipt')
    current = capture(root, receipt['paths'], list(receipt['repositories']), labels)
    changed = {k: sorted(n for n in set(receipt[k]) | set(current[k]) if receipt[k].get(n) != current[k].get(n)) for k in ['repositories', 'files', 'labels']}
    missing_labels = sorted(set(receipt['labels']) - set(labels or {}))
    missing_files = sorted(n for n, value in current['files'].items() if value is None)
    status = 'unknown' if missing_labels or missing_files else ('stale' if any(changed.values()) else 'current')
    return {'kind': 'hub-evidence-comparison', 'format_version': 1, 'status': status,
            'changed': changed, 'missing_labels': missing_labels, 'missing_files': missing_files,
            'meaning': 'Current means matching scoped inputs, not completed verification or acceptance'}


def workflow_module():
    spec = importlib.util.spec_from_file_location('hub_workflow', Path(__file__).with_name('workflow.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def binding_gaps(root, facts, receipt, require_revisions=True):
    """Reuse the same report/revision binding for Trellis and legacy resume."""
    gaps = []
    for repo in facts['repositories']:
        name = local(root, repo['path']).relative_to(root).as_posix()
        record = receipt['repositories'].get(name)
        if record is None and not require_revisions and not (local(root, repo['path']) / '.git').exists():
            continue  # File-only evidence is valid only when the project has no Git metadata.
        if not record or not repo['head'] or record['head'] != repo['head']:
            gaps.append('Repository revision is not bound: ' + name)
    for source in facts['sources']:
        if source['sha256']:
            name = source['locator'].split('#', 1)[0]
            if receipt['files'].get(name) != source['sha256']:
                gaps.append('Source digest is not bound: ' + source['id'])
    sources = {source['id']: source for source in facts['sources']}
    for check in facts['checks']:
        if check['status'] == 'passed' and not any(sources[s]['type'] == 'execution' and sources[s]['sha256'] for s in check['source_ids']):
            gaps.append('Passed check lacks hash-bound execution evidence: ' + check['id'])
    return gaps


def resume(root, facts_path, receipt, labels=None):
    root = Path(root).resolve()
    relative = Path(facts_path).resolve().relative_to(root).as_posix()
    workflow = workflow_module()
    facts = workflow.load_json(local(root, relative))
    result = workflow.summary(local(root, relative), facts)
    result['kind'] = 'task-resume'
    freshness = compare(root, receipt, labels)
    gaps = []
    if relative not in receipt['files']:
        gaps.append('Facts file is not bound to this receipt')
    for key in ('command', 'toolchain', 'environment'):
        if not receipt['labels'].get(key) or not (labels or {}).get(key):
            gaps.append('Missing current execution identity: ' + key)
    if not result['errors']:
        gaps.extend(binding_gaps(root, facts, receipt))
    if gaps or result['errors']:
        freshness['status'] = 'unknown'
    freshness['binding_gaps'] = gaps
    usable = not result['errors'] and freshness['status'] == 'current'
    result['evidence'] = freshness
    recorded_checks = facts.get('checks', []) if isinstance(facts, dict) else []
    if not isinstance(recorded_checks, list):
        recorded_checks = []
    result['effective_checks'] = [{'id': c['id'], 'recorded_status': c['status'],
                                  'effective_status': c['status'] if usable or c['status'] != 'passed' else 'not-run'}
                                 for c in recorded_checks if isinstance(c, dict) and 'id' in c and 'status' in c]
    # Summary fields are historical. Do not leave an unqualified `delivery:
    # passed` beside stale inputs, where a caller could accidentally reuse it.
    for key in ('delivery', 'acceptance', 'repository_delivery'):
        result['recorded_' + key] = result.pop(key, None)

    def effective(stage):
        view = dict(stage)
        if not usable and view.get('status') == 'passed':
            view.update(status='not-run', reason='Evidence is stale, unknown or inconsistent; re-verify')
        return view

    result['effective_delivery'] = {k: effective(v) for k, v in (result['recorded_delivery'] or {}).items()
                                    if k in workflow.STAGE_KINDS} if not result['errors'] else {}
    result['effective_acceptance'] = [effective(v) for v in result['recorded_acceptance'] or []]
    result['effective_repository_delivery'] = {r: {k: effective(v) for k, v in stages.items()}
                                               for r, stages in (result['recorded_repository_delivery'] or {}).items()}
    result['implementation_requires_review'] = not usable
    result['meaning'] = 'Historical facts unchanged; stale/unknown evidence cannot carry a passed result into this session'
    return result


def main(argv=None):
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    for name in ['capture', 'compare', 'resume']:
        p = sub.add_parser(name)
        p.add_argument('--root', type=Path, required=True)
        p.add_argument('--label', action='append', default=[], help='current command/tool/environment identity, key=value; repeatable')
        if name == 'capture':
            p.add_argument('--path', action='append', required=True)
            p.add_argument('--repo', action='append', default=[])
        else:
            p.add_argument('receipt', type=Path)
            if name == 'resume':
                p.add_argument('--facts', type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        labels = {}
        for label in args.label:
            k, sep, v = label.partition('=')
            if not sep or not k or not v or k in labels:
                raise ValueError('Labels must be unique nonempty key=value pairs')
            labels[k] = v
        if args.command == 'capture':
            result, code = capture(args.root, args.path, args.repo, labels), 0
        else:
            receipt = workflow_module().load_json(args.receipt)
            result = resume(args.root, args.facts, receipt, labels) if args.command == 'resume' else compare(args.root, receipt, labels)
            state = result.get('evidence', result)['status']
            code = 0 if state == 'current' and not result.get('errors') else 1
    except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError) as exc:
        result, code = {'status': 'unknown', 'error': str(exc)}, 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return code


if __name__ == '__main__':
    raise SystemExit(main())
