"""Check framework links, skill entrypoints and optional packaged runtime integrity.

No installation or global configuration. `sync-clients --write` only updates the
selected workspace's existing Claude compatibility layer from canonical skills.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[2]
MAX_ROOT_AGENTS_LINES = 80


def frontmatter(path):
    text = path.read_text(encoding='utf-8-sig')
    match = re.match(r'\A---\n(.*?)\n---(?:\n|$)', text, re.S)
    if not match:
        raise ValueError(f'{path.name}: missing YAML frontmatter')
    for key in ('name', 'description'):
        if not re.search(r'^' + key + r':\s*\S', match[1], re.M):
            raise ValueError(f'{path.name}: missing {key}')
    return match[0].rstrip() + '\n'


def entries(root):
    return sorted((root / '.agents/skills').glob('*/SKILL.md'))


def require_framework(root):
    if not root.is_dir() or not all((root / name).is_file() for name in ['POLICY.md', 'AGENTS.md', 'WORKFLOW.md']) or not entries(root):
        raise ValueError('Selected root is not an AI Dev Hub workspace')


def alias_text(source):
    name = source.parent.name
    return frontmatter(source) + f'\nLoad the canonical [SKILL.md](../../../.agents/skills/{name}/SKILL.md).\n\nRead its instructions and only the references needed for this task.\n'


def _thin_root_pointer(client_name):
    if client_name == 'cursor':
        return (
            '---\ndescription: AI Dev Hub v2.0 root rules pointer\nalwaysApply: true\n---\n\n'
            'Read and follow the canonical root `AGENTS.md` and `POLICY.md` in this workspace.\n'
            'Load specialist skills on demand from `.agents/skills/<name>/SKILL.md`.\n'
        )
    return (
        '# AI Dev Hub Instructions\n\n'
        'Read and follow the canonical root `AGENTS.md` and `POLICY.md` in this workspace.\n'
        'Load specialist skills on demand from `.agents/skills/<name>/SKILL.md`.\n'
    )


def sync(root, write=False, extra_clients=()):
    pending, writes = [], []
    for source in entries(root):
        for client in ['.claude', '.agent']:
            target = root / client / 'skills' / source.parent.name / 'SKILL.md'
            if target.is_symlink() or any(p.is_symlink() or (hasattr(p, 'is_junction') and p.is_junction()) for p in [target.parent, target.parent.parent, root / client]):
                raise ValueError('Compatibility entries must be ordinary directories/files')
            wanted = alias_text(source)
            if not target.is_file() or target.read_text(encoding='utf-8-sig') != wanted:
                pending.append(str(target.relative_to(root)))
                writes.append((target, wanted))
    extra_targets = {
        'cursor': root / '.cursor/rules/ai-dev-hub.mdc',
        'copilot': root / '.github/copilot-instructions.md',
    }
    for name in extra_clients:
        if name not in extra_targets:
            raise ValueError('Unsupported extra client: ' + name)
        target = extra_targets[name]
        if target.is_symlink():
            raise ValueError('Compatibility entries must be ordinary directories/files')
        wanted = _thin_root_pointer(name)
        if not target.is_file() or target.read_text(encoding='utf-8-sig') != wanted:
            pending.append(str(target.relative_to(root)))
            writes.append((target, wanted))
    if write:
        for target, wanted in writes:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(wanted, encoding='utf-8', newline='\n')
    return pending


def markdown_files(root):
    files = list(root.glob('*.md'))
    for folder in ['workflows', '.agents/skills', '.agents/tools', '.claude/skills', '.agent', '.trellis/spec']:
        files.extend((root / folder).rglob('*.md'))
    files += [root / '.tools/doc-tool/README.md', root / '.trellis/workflow.md', root / '.trellis/SOURCE.md']
    return sorted(set(p for p in files if p.is_file()))


def anchors(content):
    result, counts = set(), {}
    content = re.sub(r'^```.*?^```[^\n]*', '', content, flags=re.M | re.S)
    for heading in re.findall(r'^#{1,6}\s+(.+?)\s*#*$', content, re.M):
        heading = re.sub(r'\[([^]]+)\]\([^)]+\)', r'\1', heading)
        slug = re.sub(r'[^\w\- ]', '', heading.lower()).replace(' ', '-')
        count = counts.get(slug, 0)
        counts[slug] = count + 1
        result.add(slug + (f'-{count}' if count else ''))
    result.update(re.findall(r'<a\s+(?:id|name)=["\']([^"\']+)', content))
    return result


def check(root, bundle=False):
    errors = []
    agents_file = root / 'AGENTS.md'
    if agents_file.is_file():
        agents_lines = len(agents_file.read_text(encoding='utf-8-sig').splitlines())
        if agents_lines > MAX_ROOT_AGENTS_LINES:
            errors.append(f'AGENTS.md: exceeds hard line budget ({agents_lines} > {MAX_ROOT_AGENTS_LINES})')
    files = markdown_files(root)
    for path in files:
        content = path.read_text(encoding='utf-8-sig')
        content = re.sub(r'^```.*?^```[^\n]*', '', content, flags=re.M | re.S)
        for target in re.findall(r'\[[^\]\n]*\]\(([^)\n]+)\)', content):
            target, _, fragment = unquote(target.strip('<>')).partition('#')
            if re.match(r'^[a-zA-Z][a-zA-Z0-9+.-]*:', target) or '<' in target:
                continue
            resolved = path.parent / target if target else path
            if root.resolve() not in resolved.resolve().parents:
                errors.append(f'{path.relative_to(root)}: link escapes framework root {target}')
            elif not resolved.exists():
                errors.append(f'{path.relative_to(root)}: broken file link {target}')
            elif fragment and resolved.suffix == '.md' and fragment.lower() not in anchors(resolved.read_text(encoding='utf-8-sig')):
                errors.append(f'{path.relative_to(root)}: broken heading link {target}#{fragment}')
        for script_ref in re.findall(r'`((?:\.agents/tools|\.trellis/scripts)/[A-Za-z0-9_./-]+\.py)`', content):
            if not (root / script_ref).is_file():
                errors.append(f'{path.relative_to(root)}: stale script reference {script_ref}')
    for source in entries(root):
        try:
            header = frontmatter(source)
            name = source.parent.name
            if not re.search(r'^name:\s*' + re.escape(name) + r'\s*$', header, re.M):
                errors.append(f'{name}: folder/name mismatch')
            for client in ['.claude', '.agent']:
                alias = root / client / 'skills' / name / 'SKILL.md'
                if not alias.is_file() or frontmatter(alias) != header or f'../../../.agents/skills/{name}/SKILL.md' not in alias.read_text(encoding='utf-8-sig'):
                    errors.append(f'{name}: {client} compatibility metadata/route differs')
            if re.search(r'^disable-model-invocation:\s*true\s*$', header, re.M | re.I):
                openai_yaml = source.parent / 'agents/openai.yaml'
                if openai_yaml.is_file() and not re.search(r'^\s*allow_implicit_invocation:\s*false\s*$', openai_yaml.read_text(encoding='utf-8-sig'), re.M | re.I):
                    errors.append(f'{name}: manual-only skill agents/openai.yaml missing allow_implicit_invocation: false')
            if 'license:' in header and not (source.parent / 'SOURCE.md').is_file():
                errors.append(f'{name}: declared license without SOURCE.md')
        except ValueError as exc:
            errors.append(str(exc))
    known = {p.parent.name for p in entries(root)}
    for client in ['.claude', '.agent']:
        for alias in (root / client / 'skills').glob('*/SKILL.md'):
            if alias.parent.name not in known:
                errors.append(f'{alias.parent.name}: orphaned {client} entry')
    upstream_count = 0
    upstream = root / '.trellis/upstream-manifest.json'
    if upstream.is_file():
        for record in json.loads(upstream.read_text(encoding='utf-8'))['files']:
            path = (root / record['path']).resolve()
            if root.resolve() not in path.parents or not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != record['sha256']:
                errors.append('trellis: packaged source differs: ' + record['path'])
            upstream_count += 1
    manifest_count = 0
    if bundle:
        base = root / '.tools/doc-tool'
        manifest = json.loads((base / 'bundle.json').read_text(encoding='utf-8-sig'))
        for record in manifest['files']:
            path = (base / record['path']).resolve()
            if base.resolve() not in path.parents or not path.is_file():
                errors.append('doc-tool: missing/outside manifest path ' + record['path'])
                continue
            raw = path.read_bytes()
            if len(raw) != record['bytes'] or hashlib.sha256(raw).hexdigest() != record['sha256']:
                errors.append('doc-tool: manifest mismatch ' + record['path'])
            manifest_count += 1
    return {'kind': 'hub-maintenance', 'format_version': 1, 'ok': not errors,
            'markdown_files': len(files), 'skills': len(known), 'bundle_files_checked': manifest_count,
            'trellis_sources_checked': upstream_count, 'errors': errors,
            'meaning': 'Static consistency only; client triggering, actual tool execution and business outcomes are not tested'}


def main(argv=None):
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('check').add_argument('--bundle', action='store_true')
    sync_parser = sub.add_parser('sync-clients')
    sync_parser.add_argument('--write', action='store_true')
    sync_parser.add_argument('--extra-clients', default='', help='Optional comma-separated extra clients: cursor,copilot')
    args = parser.parse_args(argv)
    try:
        root = args.root.resolve()
        require_framework(root)
        if args.command == 'check':
            result = check(root, args.bundle)
            code = 0 if result['ok'] else 1
        else:
            extras = [c.strip() for c in args.extra_clients.split(',') if c.strip()]
            pending = sync(root, args.write, extra_clients=extras)
            result = {'changed' if args.write else 'would_change': pending}
            code = 0
    except (ValueError, OSError, KeyError) as exc:
        result, code = {'error': str(exc)}, 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return code


if __name__ == '__main__':
    raise SystemExit(main())
