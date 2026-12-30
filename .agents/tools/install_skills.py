"""Install, verify or retire a client's AI Dev Hub skills. Python 3.10+, stdlib."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import sys
import tempfile
import uuid

SOURCE = Path(__file__).resolve().parents[1] / 'skills'
CLIENTS = {'codex': '.agents', 'claude': '.claude', 'gemini': '.gemini'}
VERSION = '1.3.0-beta'


def reject_link(path: Path):
    try:
        mode = path.lstat()
    except FileNotFoundError:
        return
    if stat.S_ISLNK(mode.st_mode) or getattr(mode, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError(f'linked path, left untouched: {path}')


def inventory(folder: Path) -> dict[str, str]:
    """Record relative paths including empty directories. Never follow junctions."""
    result = {}

    def visit(path):
        reject_link(path)
        key = path.relative_to(folder).as_posix()
        if path.is_dir():
            if path != folder:
                result[key + '/'] = ''
            for child in sorted(path.iterdir()):
                visit(child)
        elif path.is_file() and path != folder:
            result[key] = hashlib.sha256(path.read_bytes()).hexdigest()
        else:
            raise ValueError(f'unexpected file type: {path}')

    visit(folder)
    return result


def valid_name(name):
    if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', name) or len(name) > 64:
        return False
    return not (os.path.isreserved(name) if hasattr(os.path, 'isreserved') else Path(name).is_reserved())


def load_manifest(path, client):
    reject_link(path)
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding='utf-8'))
    if (not isinstance(data, dict) or data.get('schema') != 1 or data.get('client') != client
            or not isinstance(data.get('skills'), dict)):
        raise ValueError(f'invalid manifest: {path}')
    for name, entry in data['skills'].items():
        if (not valid_name(name) or not isinstance(entry, dict) or not isinstance(entry.get('files'), dict)
                or 'SKILL.md' not in entry['files'] or not isinstance(entry.get('version'), str)):
            raise ValueError(f'invalid skill record: {name}')
    return data['skills']


def publish_one(name, src, target, old, desired, manifest, client, records):
    """Stage and verify before swapping. Save previous copies outside discovery."""
    state = manifest.parent
    state.mkdir(parents=True, exist_ok=True)
    target.parent.mkdir(parents=True, exist_ok=True)
    backup = state / 'backups' / uuid.uuid4().hex / name
    updated = dict(records)
    with tempfile.TemporaryDirectory(dir=state) as temp:
        staged = Path(temp) / name
        if desired is not None:
            shutil.copytree(src, staged, symlinks=True)
            if inventory(staged) != desired:
                raise ValueError(f'source changed during copy: {name}')
            updated[name] = {'version': VERSION, 'files': desired}
        else:
            updated.pop(name)
        pending = Path(temp) / 'manifest.json'
        pending.write_text(json.dumps({'schema': 1, 'client': client, 'skills': updated},
                                      ensure_ascii=False, indent=2), encoding='utf-8')
        reject_link(target)
        if (inventory(target) if target.exists() else None) != old or load_manifest(manifest, client) != records:
            raise ValueError(f'concurrent change: {target}')
        if old is not None:
            reject_link(backup.parent.parent)
            backup.parent.mkdir(parents=True)
            target.rename(backup)
        installed = False
        try:
            if desired is not None:
                staged.rename(target)
                installed = True
                if inventory(target) != desired:
                    raise ValueError(f'copy mismatch: {target}')
            pending.replace(manifest)
        except Exception:
            if installed:
                target.rename(staged)
            if old is not None:
                backup.rename(target)
            raise
    if old is not None:
        print(f'backup: {backup}')
    return updated


def manage(action, client, *, home, source=SOURCE, replace=False):
    if action not in ('install', 'uninstall', 'check'):
        raise ValueError(f'unknown action: {action}')
    home = home.resolve(strict=True)
    dest = home / CLIENTS[client] / 'skills'
    manifest = home / '.ai-dev-hub' / client / 'manifest.json'
    for path in (dest.parent, dest, manifest.parent.parent, manifest.parent):
        reject_link(path)
    if source.resolve().is_relative_to(dest.resolve()) or dest.resolve().is_relative_to(source.resolve()):
        raise ValueError('overlapping source and destination')
    records = load_manifest(manifest, client)
    bundle = {}
    if action != 'uninstall':
        reject_link(source)
        for folder in sorted(source.iterdir()):
            if not valid_name(folder.name):
                raise ValueError(f'invalid skill directory: {folder}')
            files = inventory(folder)
            if 'SKILL.md' not in files:
                raise ValueError(f'missing SKILL.md: {folder}')
            bundle[folder.name] = files
        if not bundle:
            raise ValueError('empty release')

    print(f'{client}: {dest}')
    ok = True
    for name in sorted(records.keys() | bundle.keys()):
        target = dest / name
        reject_link(target)
        actual = inventory(target) if target.exists() else None
        tracked = records.get(name)
        expected = tracked['files'] if tracked else None
        desired = bundle.get(name)
        may_replace = action == 'install' and replace and desired is not None
        if actual is not None and actual != expected and not may_replace:
            print(f'{name}: {"locally modified" if tracked else "unmanaged"} (preserved)')
            if expected is not None:
                for path in sorted(expected.keys() | actual.keys()):
                    if actual.get(path) != expected.get(path):
                        change = 'extra' if path not in expected else 'missing' if path not in actual else 'changed'
                        print(f'  {change}: {path}')
            ok = False
        elif tracked and tracked['version'] == VERSION and actual == desired == expected:
            print(f'{name}: OK')
        elif action == 'check':
            print(f'{name}: {"retired" if desired is None else "missing" if actual is None else "outdated"}')
            ok = False
        else:
            records = publish_one(name, source / name, target, actual, desired, manifest, client, records)
            print(f'{name}: {"installed " + VERSION if desired else "removed"}')
    return ok


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['install', 'check', 'uninstall'])
    parser.add_argument('client', choices=[*CLIENTS, 'all'])
    parser.add_argument('--replace', action='store_true', help='back up and replace unmanaged or edited copies')
    args = parser.parse_args(argv)
    if args.replace and (args.action != 'install' or args.client == 'all'):
        parser.error('--replace is only for installing one named client')
    status = 0
    for client in CLIENTS if args.client == 'all' else [args.client]:
        try:
            if not manage(args.action, client, home=Path.home(), replace=args.replace):
                status = max(status, 1)
        except (ValueError, OSError) as exc:
            print(f'{client}: {exc}', file=sys.stderr)
            status = 2
    return status


if __name__ == '__main__':
    raise SystemExit(main())
