"""Summarize self samples in a V8 CPU profile without starting or attaching to a process."""
import argparse
from collections import Counter
import gzip
import json
from pathlib import Path
import sys
from urllib.parse import urlsplit
import zlib


def node_id(value):
    if type(value) is not int or value < 1:
        raise ValueError('invalid V8 node ID')
    return value


def summarize(profile):
    nodes = profile.get('nodes') if isinstance(profile, dict) else None
    if not isinstance(nodes, list) or not nodes:
        raise ValueError('expected V8 CPU profile nodes')
    frames, children, parents = {}, {}, {}
    for node in nodes:
        key = node_id(node.get('id') if isinstance(node, dict) else None)
        frame = node.get('callFrame')
        if key in frames or not isinstance(frame, dict) or not isinstance(frame.get('functionName'), str):
            raise ValueError(f'invalid or repeated frame {key}')
        frames[key] = frame
        children[key] = node.get('children', [])
        if not isinstance(children[key], list):
            raise ValueError(f'invalid children at {key}')
        for child in children[key]:
            if node_id(child) in parents:
                raise ValueError(f'multiple parents at {child}')
            parents[child] = key

    roots = frames.keys() - parents.keys()
    if len(roots) != 1 or not parents.keys() <= frames.keys():
        raise ValueError('expected a single rooted call tree with known children')
    pending = list(roots)
    seen = set()
    while pending:
        key = pending.pop()
        seen.add(key)
        pending.extend(children[key])
    if len(seen) != len(frames):
        raise ValueError('disconnected cycle in call tree')

    samples = profile.get('samples')
    if not isinstance(samples, list) or not samples:
        raise ValueError('missing CPU samples')
    counts = Counter(node_id(s) for s in samples)
    if not counts.keys() <= frames.keys():
        raise ValueError('sample refers to a missing node')
    hotspots = []
    for key, count in counts.most_common(10):
        frame = frames[key]
        stack, current = [], key
        while current is not None:
            stack.append(frames[current]['functionName'] or '(anonymous)')
            current = parents.get(current)
        url, line = frame.get('url'), frame.get('lineNumber')
        # Leave full paths, credentials and query parameters in the original file.
        filename = None
        if isinstance(url, str) and url and not url.lower().startswith('data:'):
            filename = urlsplit(url).path.replace('\\', '/').split('/')[-1] or None
        location = line + 1 if filename and type(line) is int and line >= 0 else None
        hotspots.append(dict(node=key, function=stack[0], file=filename, line=location,
                             self_samples=count, stack=stack[::-1]))
    return dict(samples=len(samples), hotspots=hotspots)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('profile', type=Path)
    path = parser.parse_args().profile
    try:
        reader = gzip.open if path.suffix == '.gz' else open
        with reader(path, 'rt', encoding='utf-8-sig') as source:
            print(json.dumps(summarize(json.load(source))))
        return 0
    except (OSError, EOFError, ValueError, zlib.error) as exc:
        print(json.dumps({'error': str(exc)}))
        return 2


if __name__ == '__main__':
    sys.exit(main())
