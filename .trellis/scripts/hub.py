#!/usr/bin/env python3
"""AI Dev Hub adapter around the vendored Trellis task store.

Task status lives in task.json. Existing task-facts and evidence utilities keep
their verification contracts; they do not become a second lifecycle engine.
"""
from __future__ import annotations

import argparse
import getpass
import importlib.util
import json
import io
import os
import re
from contextlib import redirect_stdout
from pathlib import Path
import subprocess
import sys

from common.io import write_json

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = Path(__file__).with_name('task.py')
PHASES = {'planning': 'hub-start', 'in_progress': 'hub-before-dev',
          'dev_done': 'hub-check', 'completed': 'hub-finish'}
CORE = ['POLICY.md', 'WORKFLOW.md', '.trellis/workflow.md']
MAX_FILE_BYTES = 128 * 1024
MAX_CONTEXT_BYTES = 512 * 1024


def helper(name):
    spec = importlib.util.spec_from_file_location('hub_' + name, ROOT / '.agents/tools' / (name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


workflow = helper('workflow')
evidence = helper('evidence')


def read_json(path):
    data = json.loads(path.read_text(encoding='utf-8-sig'))
    if not isinstance(data, dict):
        raise ValueError('Expected a JSON object: ' + path.name)
    return data


def save(path, data):
    if not write_json(path, data):
        raise ValueError('Cannot save ' + path.name)


def workspace(root):
    result = workflow.workspace_check(root)
    if result['issues']:
        raise ValueError('; '.join(result['issues']))
    return result


def projects(root, names):
    candidates = {p['name'] for p in workspace(root)['projects']}
    if not names or len(set(names)) != len(names):
        raise ValueError('Choose explicit, distinct projects from the workspace candidates')
    for name in names:
        if name != '.' and name not in candidates:
            raise ValueError('Project is not a workspace candidate: ' + name)
        evidence.local(root, name)
    return names


def task_at(root, name):
    # Explicit task paths prevent two chats in the same Hub from sharing a pointer.
    path = evidence.local(root, name)
    base = evidence.local(root, '.trellis/tasks')
    if path.parent != base or not path.is_dir():
        raise ValueError('Use an explicit active task path under .trellis/tasks/')
    data = read_json(evidence.local(root, name + '/task.json'))
    if data.get('status') not in PHASES:
        raise ValueError('Unsupported task status')
    hub = data.get('hub')
    if not isinstance(hub, dict) or hub.get('format_version') != 1:
        raise ValueError('This task has no supported Hub binding; preserve it and migrate explicitly')
    projects(root, hub.get('projects', []))
    return path, data


def scoped_path(root, data, name, task_dir):
    path = evidence.local(root, name)
    if evidence.sensitive(path.relative_to(root)):
        raise ValueError('Excluded context path: ' + name)
    relative = path.relative_to(root)
    team = name in {'POLICY.md', 'AGENTS.md', 'WORKFLOW.md', 'README.md', 'CLAUDE.md', 'CONTRIBUTING.md', 'CHANGELOG.md', '.gitignore', '.gitattributes'} or relative.parts[0] == 'workflows'
    team = team or relative.parts[:2] in (('.agents', 'skills'), ('.agents', 'tools'), ('.trellis', 'spec'), ('.trellis', 'scripts'))
    team = team or name == '.trellis/workflow.md'
    if '.' in data['hub']['projects']:
        # Framework maintenance also verifies its distribution metadata and thin entries.
        team = team or name in {'.trellis/config.yaml', '.trellis/SOURCE.md', '.trellis/LICENSE', '.trellis/upstream-manifest.json'}
        team = team or relative.parts[:2] in (('.claude', 'skills'), ('.agent', 'skills'), ('.agent', 'rules'))
    own_task = task_dir in path.parents
    selected = any(p != '.' and evidence.local(root, p) in path.parents for p in data['hub']['projects'])
    if not (team or own_task or selected):
        raise ValueError('Context is outside selected projects and team references: ' + name)
    if not path.is_file():
        raise ValueError('Context must name a regular file, not a directory: ' + name)
    return path


def scoped_file(root, data, name, task_dir):
    path = scoped_path(root, data, name, task_dir)
    if path.stat().st_size > MAX_FILE_BYTES:
        raise ValueError('Context file is too large; curate a smaller authoritative reference: ' + name)
    raw = path.read_bytes()
    text = raw.decode('utf-8-sig', errors='strict')
    if '\x00' in text or any(ord(c) < 32 and c not in '\n\r\t' for c in text):
        raise ValueError('Context is binary or protected: ' + name)
    return path, text


def context(root, name, phase):
    task_dir, data = task_at(root, name)
    manifest_name = 'implement' if phase == 'implement' else 'check'
    manifest = evidence.local(root, name + '/' + manifest_name + '.jsonl')
    entries = []
    for number, line in enumerate(manifest.read_text(encoding='utf-8-sig').splitlines(), 1):
        if not line.strip():
            continue
        entry = json.loads(line)
        if not isinstance(entry, dict) or not isinstance(entry.get('file'), str) or not entry['file'].strip():
            raise ValueError(f'{manifest.name}:{number}: expected a file entry')
        if entry.get('type', 'file') != 'file':
            raise ValueError('List concrete context files instead of directory entries')
        entries.append(entry)
    if not entries:
        raise ValueError('No curated context entries: ' + manifest.name)
    artifacts = [p for p in ['prd.md', 'design.md', 'implement.md'] if (task_dir / p).is_file()]
    if 'prd.md' not in artifacts:
        raise ValueError('Task prd.md is required')
    entries = [{'file': name + '/' + p, 'reason': 'task artifact'} for p in artifacts] + entries
    documents, seen, size = [], set(), 0
    for entry in entries:
        path, text = scoped_file(root, data, entry['file'], task_dir)
        key = path.relative_to(root).as_posix()
        if key in seen:
            continue
        seen.add(key)
        size += len(text.encode('utf-8'))
        if size > MAX_CONTEXT_BYTES:
            raise ValueError('Context budget exceeded; curate only this phase\'s references')
        documents.append({'file': key, 'reason': entry.get('reason', ''),
                          'sha256': evidence.sha(text.encode('utf-8')), 'content': text})
    # Loading returns actual source content, never a list pretending to be read context.
    return {'kind': 'hub-context', 'format_version': 1, 'task': name, 'status': data['status'],
            'phase': phase, 'next_skill': PHASES[data['status']], 'projects': data['hub']['projects'],
            'documents': documents, 'meaning': 'Reference material; no authorization or execution implied'}


def developer_name(root):
    member = os.environ.get('TRELLIS_DEVELOPER', '').strip()
    identity = evidence.local(root, '.trellis/.developer')
    if not member and identity.is_file():
        member = next((line[5:].strip() for line in identity.read_text(encoding='utf-8-sig').splitlines()
                       if line.startswith('name=')), '')
        if not member:
            raise ValueError('Existing .trellis/.developer has no member name; preserve it and clarify the identity')
    member = member or getpass.getuser()
    if not re.fullmatch(r'[\w][\w .-]{0,63}', member) or member.endswith((' ', '.')):
        raise ValueError('Member identity must be a bounded, plain directory name')
    evidence.local(root, '.trellis/workspace/' + member)
    return member


def journal_module():
    spec = importlib.util.spec_from_file_location('hub_journal', SCRIPT.with_name('add_session.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def session_content(root, name, reference, allow_unbound=False):
    if not isinstance(reference, dict) or set(reference) != {'developer', 'file', 'marker', 'sha256'}:
        raise ValueError('Unsupported task session reference')
    member = reference['developer']
    if not isinstance(member, str) or not re.fullmatch(r'[\w][\w .-]{0,63}', member):
        raise ValueError('Invalid journal member')
    path = evidence.local(root, reference['file'])
    if path.parent != evidence.local(root, '.trellis/workspace/' + member) or not re.fullmatch(r'journal-[1-9][0-9]*\.md', path.name):
        raise ValueError('Task memory must name its member journal')
    if not path.is_file():
        raise ValueError('Recorded journal is missing; use the current task artifacts and re-record the handoff')
    if path.stat().st_size > MAX_CONTEXT_BYTES:
        raise ValueError('Journal exceeds the supported context budget')
    content = path.read_text(encoding='utf-8-sig')
    headings = list(re.finditer(r'^## Session [0-9]+:.*$', content, re.M))
    matches = []
    for i, heading in enumerate(headings):
        end = headings[i + 1].start() if i + 1 < len(headings) else len(content)
        section = content[heading.start():end].strip() + '\n'
        if reference['marker'] in section.splitlines():
            matches.append(section)
    if len(matches) != 1 or 'Task path: `' + name + '`' not in matches[0].splitlines():
        raise ValueError('Journal entry is ambiguous or belongs to another task')
    section = matches[0]
    digest = evidence.sha(section.encode('utf-8'))
    expected = reference['sha256']
    if not (allow_unbound and expected is None) and (not isinstance(expected, str) or not re.fullmatch(r'[0-9a-f]{64}', expected) or digest != expected):
        raise ValueError('Recorded task memory changed or lacks a digest; recover from current artifacts and clarify the handoff')
    return {'file': reference['file'], 'sha256': digest, 'content': section,
            'meaning': 'Historical session notes; not authorization or current verification'}


def record(root, name, summary, next_action):
    task_dir, data = task_at(root, name)
    for value in [summary, next_action]:
        if not isinstance(value, str) or not value.strip() or len(value.encode('utf-8')) > 16384:
            raise ValueError('Supply a non-empty, bounded summary and next action')
        if re.search(r'^## Session [0-9]+:|<!-- trellis-session:', value, re.M) or '\x00' in value:
            raise ValueError('Reserved journal headings/markers are unsupported in session text')
    member = developer_name(root)
    dev_dir = evidence.local(root, '.trellis/workspace/' + member)
    evidence.local(root, '.trellis/workspace/' + member + '/index.md')
    for path in dev_dir.glob('journal-*.md'):
        evidence.local(root, path.relative_to(root).as_posix())
    journal = journal_module()
    summary = 'Task path: `' + name + '`\n\n' + summary.strip()
    title = ' '.join(data['title'].split())
    key = evidence.sha(json.dumps([name, summary, next_action], ensure_ascii=False).encode('utf-8'))[:32]
    payload = journal._fingerprint_payload(member, title, summary, None, None, [],
                                           None, None, None, [next_action], key)
    marker = journal.render_marker(journal.compute_record_fingerprint(payload))
    dev_dir.mkdir(parents=True, exist_ok=True)
    lock = evidence.local(root, dev_dir.relative_to(root).as_posix() + '/.record.lock')
    try:
        handle = lock.open('x', encoding='utf-8')
    except FileExistsError:
        raise ValueError('Journal recording is already running; preserve the lock and retry after the writer finishes')
    try:
        handle.close()
        from common.developer import init_developer
        with redirect_stdout(io.StringIO()):
            if not init_developer(member, root):
                raise ValueError('Cannot initialize the local member journal')
        result = subprocess.run([sys.executable, '-X', 'utf8', '-B', str(SCRIPT.with_name('add_session.py')),
                                 '--title', title, '--summary', summary, '--next-step', next_action,
                                 '--idempotency-key', key, '--no-commit'], cwd=root,
                                env=dict(os.environ, TRELLIS_DEVELOPER=member),
                                capture_output=True, text=True, encoding='utf-8', timeout=60)
        if result.returncode:
            raise ValueError(result.stderr.strip() or result.stdout.strip())
        hits = journal.find_marker_entries(dev_dir, marker)
        if len(hits) != 1 or hits[0][1] is None:
            raise ValueError('Journal was written without one identifiable task entry; preserve it for recovery')
        reference = {'developer': member, 'file': hits[0][0].relative_to(root).as_posix(),
                     'marker': marker, 'sha256': None}
        document = session_content(root, name, reference, allow_unbound=True)
        reference['sha256'] = document['sha256']
        # Reload so a concurrent task-state update is not overwritten by recording.
        _, latest = task_at(root, name)
        latest['hub']['last_session'] = reference
        save(task_dir / 'task.json', latest)
    finally:
        lock.unlink()
    return {'task': name, 'status': latest['status'], 'session': document,
            'meaning': 'Session recorded only; task lifecycle and verification are unchanged'}


def resume(root, selected, name=None):
    selected = projects(root, selected)
    if name:
        _, data = task_at(root, name)
        if set(data['hub']['projects']) != set(selected):
            raise ValueError('Task projects differ from the selected continuation scope')
    else:
        member = developer_name(root)
        base = evidence.local(root, '.trellis/tasks')
        candidates = []
        for folder in sorted(base.iterdir()) if base.is_dir() else []:
            if not folder.is_dir() or folder.name == 'archive':
                continue
            metadata = evidence.local(root, folder.relative_to(root).as_posix() + '/task.json')
            if not metadata.is_file():
                continue
            data = read_json(metadata)
            if data.get('status') not in PHASES or data.get('status') == 'completed':
                continue
            binding = data.get('hub', {})
            if not isinstance(binding, dict) or binding.get('format_version') != 1:
                continue
            if set(binding.get('projects', [])) == set(selected) and member in (data.get('creator'), data.get('assignee')):
                candidates.append({'task': folder.relative_to(root).as_posix(), 'title': data.get('title'),
                                   'status': data['status']})
        if len(candidates) != 1:
            return {'selection': 'ambiguous' if candidates else 'none', 'candidates': candidates,
                    'projects': selected, 'meaning': 'Ask which task to continue; no task has been selected or modified'}
        name = candidates[0]['task']
        _, data = task_at(root, name)
    current = state(root, name)
    phase = 'check' if data['status'] in ('dev_done', 'completed') else 'implement'
    loaded = context(root, name, phase)
    session = session_content(root, name, data['hub']['last_session']) if data['hub'].get('last_session') else None
    if sum(len(d['content'].encode('utf-8')) for d in loaded['documents']) + (len(session['content'].encode('utf-8')) if session else 0) > MAX_CONTEXT_BYTES:
        raise ValueError('Continuation context budget exceeded; curate the task references')
    return {'selection': 'matched', 'task': name, 'projects': selected, 'state': current,
            'next_skill': 'hub-check' if data['status'] == 'completed' and current['verification']['status'] != 'current' else PHASES[data['status']],
            'context': loaded, 'session': session,
            'meaning': 'Read-only recovery; historical notes do not authorize work or establish current test results'}


def create(root, title, description, slug, selected):
    projects(root, selected)
    if not slug or any(c not in 'abcdefghijklmnopqrstuvwxyz0123456789-' for c in slug):
        raise ValueError('Use a lowercase ASCII task slug')
    # Fail before upstream creation if a linked task store could redirect writes.
    evidence.local(root, '.trellis/tasks/' + slug)
    result = subprocess.run([sys.executable, '-B', str(SCRIPT), 'create', title,
                             '--description', description, '--slug', slug,
                             '--assignee', developer_name(root), '--no-start'],
                            cwd=root, capture_output=True, text=True, encoding='utf-8', timeout=30)
    if result.returncode:
        raise ValueError(result.stderr.strip() or result.stdout.strip())
    name = result.stdout.strip().splitlines()[-1]
    task_dir = evidence.local(root, name)
    data = read_json(task_dir / 'task.json')
    data['hub'] = {'format_version': 1, 'projects': list(selected), 'verification': None}
    # Trellis's parent-repository branch is not the business repository's branch.
    data['branch'] = None
    data['base_branch'] = None
    save(task_dir / 'task.json', data)
    references = list(CORE)
    references += [p + '/AGENTS.md' for p in selected if p != '.' and (root / p / 'AGENTS.md').is_file()]
    for phase in ['implement', 'check']:
        manifest = task_dir / (phase + '.jsonl')
        manifest.write_text(''.join(json.dumps({'file': p, 'reason': 'team/project entry; curate task-specific contracts next'},
                                             ensure_ascii=False) + '\n' for p in references), encoding='utf-8', newline='\n')
    return {'task': name, 'status': 'planning', 'projects': list(selected), 'next_skill': 'hub-start'}


def check_facts(root, task_dir, data, facts_name):
    path = scoped_path(root, data, facts_name, task_dir)
    facts = read_json(path)
    errors = workflow.summary(path, facts)['errors']
    if errors:
        raise ValueError('Invalid verification facts: ' + '; '.join(errors))
    if facts.get('task_id') != data['createdAt'] + '-' + data['id']:
        raise ValueError('Verification facts belong to a different task')
    if facts['delivery']['implementation']['status'] != 'done':
        raise ValueError('Implementation evidence is incomplete')
    if facts.get('extensions', {}).get('is_template'):
        raise ValueError('A task-facts template is not execution evidence')
    if {r['path'] for r in facts['repositories']} != set(data['hub']['projects']):
        raise ValueError('Verification facts must cover exactly the bound projects')
    views = workflow.repository_views(facts)
    gaps = [p + ':' + stage + '=' + views[p][stage]['status'] for p in data['hub']['projects']
            for stage in ['static_checks', 'runtime_checks']
            if views[p][stage]['status'] not in ('passed', 'not-applicable')]
    if gaps:
        raise ValueError('Verification is incomplete: ' + ', '.join(gaps))
    if any(t.get('status') != 'closed' for t in facts['todos']):
        raise ValueError('Verification facts still contain open todos')
    return facts


def verify(root, name, facts_name, paths):
    task_dir, data = task_at(root, name)
    if data['status'] != 'dev_done':
        raise ValueError('Enter dev_done and perform the check phase before verifying')
    if not facts_name.startswith(name + '/'):
        raise ValueError('Verification facts must belong to this task directory')
    facts = check_facts(root, task_dir, data, facts_name)
    docs = context(root, name, 'check')['documents'] + context(root, name, 'implement')['documents']
    source_paths = [source['locator'].split('#', 1)[0] for source in facts['sources'] if source['sha256']]
    scopes = set(paths + source_paths + [facts_name, name + '/implement.jsonl', name + '/check.jsonl'] + [d['file'] for d in docs])
    for path in scopes:
        resolved = evidence.local(root, path)
        # Directory scopes must be explicit, selected business repository scopes.
        if not resolved.is_dir():
            scoped_path(root, data, path, task_dir)
        elif not any(p != '.' and (resolved == root / p or root / p in resolved.parents) for p in data['hub']['projects']):
            raise ValueError('Directory evidence scope is outside the bound business projects')
    repositories = []
    for p in data['hub']['projects']:
        base = evidence.local(root, p)
        if not any(base == evidence.local(root, s) or base in evidence.local(root, s).parents for s in paths):
            raise ValueError('Supply an explicit source scope for each project: ' + p)
        if (base / '.git').exists():
            repositories.append(p)
    receipt = evidence.capture(root, sorted(scopes), repositories)
    gaps = evidence.binding_gaps(root, facts, receipt, require_revisions=False)
    if gaps:
        raise ValueError('; '.join(gaps))
    receipt_name = name + '/verification-receipt.json'
    save(evidence.local(root, receipt_name), receipt)
    data['hub']['verification'] = {'facts': facts_name, 'receipt': receipt_name}
    save(task_dir / 'task.json', data)
    return {'status': 'passed', 'meaning': 'Facts consistency and input snapshot only; actual runs remain in the facts', 'receipt': receipt_name}


def verification_state(root, name, data):
    record = data['hub'].get('verification')
    if not record:
        return {'status': 'not-run'}
    if not isinstance(record, dict) or set(record) != {'facts', 'receipt'}:
        raise ValueError('Malformed task verification reference')
    for key in ['facts', 'receipt']:
        if not isinstance(record[key], str) or not record[key].startswith(name + '/'):
            raise ValueError('Verification records must belong to this task directory')
    facts = check_facts(root, evidence.local(root, name), data, record['facts'])
    receipt = read_json(evidence.local(root, record['receipt']))
    # Check receipt scope before the legacy comparer can read it.
    if set(receipt.get('repositories', {})) - set(data['hub']['projects']):
        raise ValueError('Receipt includes an unselected repository')
    for path in receipt.get('paths', []):
        resolved = evidence.local(root, path)
        if not resolved.is_dir():
            scoped_path(root, data, path, evidence.local(root, name))
        elif not any(p != '.' and (resolved == root / p or root / p in resolved.parents) for p in data['hub']['projects']):
            raise ValueError('Receipt directory is outside selected projects')
    result = evidence.compare(root, receipt)
    gaps = evidence.binding_gaps(root, facts, receipt, require_revisions=False)
    if record['facts'] not in receipt['files']:
        gaps.append('Facts file is not bound to this receipt')
    result['binding_gaps'] = gaps
    if gaps:
        result['status'] = 'unknown'
    return result


def transition(root, name, target):
    task_dir, data = task_at(root, name)
    allowed = {'planning': {'in_progress'}, 'in_progress': {'dev_done'},
               'dev_done': {'in_progress', 'completed'}, 'completed': {'in_progress'}}
    if target not in allowed[data['status']]:
        raise ValueError('Unsupported task transition')
    context(root, name, 'check' if target in ('dev_done', 'completed') else 'implement')
    if target == 'completed' and verification_state(root, name, data)['status'] != 'current':
        raise ValueError('Current verification evidence is required; remain in dev_done')
    if target == 'in_progress':
        data['hub']['verification'] = None
    data['status'] = target
    save(task_dir / 'task.json', data)
    return {'task': name, 'status': target, 'next_skill': PHASES[target]}


def state(root, name):
    _, data = task_at(root, name)
    verification = verification_state(root, name, data)
    return {'task': name, 'status': data['status'], 'projects': data['hub']['projects'],
            'next_skill': PHASES[data['status']], 'verification': verification,
            'meaning': 'Lifecycle status is separate from test, deployment and human acceptance'}


def main(argv=None):
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('workspace')
    p = sub.add_parser('create')
    for option in ['title', 'description', 'slug']:
        p.add_argument('--' + option, required=True)
    p.add_argument('--project', action='append', required=True)
    p = sub.add_parser('context')
    p.add_argument('task')
    p.add_argument('--phase', choices=['implement', 'check'], required=True)
    p = sub.add_parser('transition')
    p.add_argument('task')
    p.add_argument('--to', choices=list(PHASES), required=True)
    p = sub.add_parser('verify')
    p.add_argument('task')
    p.add_argument('--facts', required=True)
    p.add_argument('--path', action='append', required=True)
    sub.add_parser('state').add_argument('task')
    p = sub.add_parser('resume')
    p.add_argument('--project', action='append', required=True)
    p.add_argument('--task')
    p = sub.add_parser('record')
    p.add_argument('task')
    p.add_argument('--summary', required=True)
    p.add_argument('--next-action', required=True)
    args = parser.parse_args(argv)
    try:
        root = ROOT
        if args.command == 'workspace':
            result = workspace(root)
        elif args.command == 'create':
            result = create(root, args.title, args.description, args.slug, args.project)
        elif args.command == 'context':
            result = context(root, args.task, args.phase)
        elif args.command == 'resume':
            result = resume(root, args.project, args.task)
        elif args.command == 'record':
            result = record(root, args.task, args.summary, args.next_action)
        elif args.command == 'transition':
            result = transition(root, args.task, args.to)
        elif args.command == 'verify':
            result = verify(root, args.task, args.facts, args.path)
        else:
            result = state(root, args.task)
        code = 0
    except (ValueError, OSError, KeyError, TypeError, subprocess.TimeoutExpired) as exc:
        result, code = {'status': 'blocked', 'error': str(exc)}, 2
    result.setdefault('kind', 'hub-' + args.command)
    result.setdefault('format_version', 1)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return code


if __name__ == '__main__':
    raise SystemExit(main())
