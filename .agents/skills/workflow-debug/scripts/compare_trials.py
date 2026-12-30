"""Compare recorded observations against a predeclared plan. Never runs a candidate."""
import argparse
import json
import math
from pathlib import Path
import sys


def read_object(path):
    obj = json.loads(path.read_text(encoding='utf-8-sig'))
    if not isinstance(obj, dict):
        raise ValueError(f'expected an object: {path.name}')
    return obj


def labels(values):
    if (not isinstance(values, list) or not all(isinstance(v, str) and v.strip() for v in values)
            or len(set(values)) != len(values)):
        raise ValueError('expected a list of unique nonempty observation IDs')
    return set(values)


def compare(path):
    tasks = read_object(path).get('tasks')
    if not isinstance(tasks, list) or not tasks:
        raise ValueError('expected a nonempty tasks array')
    folder = path.resolve().parent
    used, ids, reports, arms = set(), set(), [], {}
    for task in tasks:
        if not isinstance(task, dict) or not isinstance(task.get('id'), str) or not task['id'].strip():
            raise ValueError('missing task ID')
        name, runs = task['id'], task.get('runs')
        if name in ids or not isinstance(runs, dict) or sorted(runs) not in (list('AB'), list('ABC')):
            raise ValueError(f'{name}: need a unique task and runs A/B or A/B/C')
        ids.add(name)
        if arms and runs.keys() != arms.keys():
            raise ValueError('all tasks need the same arms')
        expected = labels(task.get('expected'))
        context, results = task.get('context'), {}
        if 'context' in task and (not isinstance(context, str) or not context.strip()):
            raise ValueError(f'{name}: invalid planned context')
        for arm, filename in sorted(runs.items()):
            if not isinstance(filename, str) or Path(filename).is_absolute():
                raise ValueError('expected relative paths to JSON recordings')
            record = (folder / filename).resolve(strict=True)
            if not record.is_relative_to(folder) or record.suffix != '.json' or not record.is_file():
                raise ValueError('each recording must be a JSON file inside the plan directory')
            info = record.stat()
            identity = (info.st_dev, info.st_ino)
            if identity in used:
                raise ValueError(f'{name}/{arm}: reused recording')
            used.add(identity)
            data = read_object(record)
            key = data.get('context')
            if (data.get('status') != 'completed' or not isinstance(key, str) or not key.strip()
                    or (context is not None and key != context)):
                raise ValueError(f'{name}/{arm}: incomplete or unmatched conditions')
            context = key
            actual = labels(data.get('observed'))
            missed, extra = sorted(expected - actual), sorted(actual - expected)
            results[arm] = dict(record=filename, missed=missed, extra=extra)
            counts = arms.setdefault(arm, dict(matched=0, missed=0, extra=0, corrections=0, seconds=0, tokens=0))
            counts['matched'] += actual == expected
            counts['missed'] += len(missed)
            counts['extra'] += len(extra)
            for metric in ('corrections', 'seconds', 'tokens'):
                value = data.get(metric)
                if value is None:
                    counts[metric] = None
                elif not (type(value) is int or (metric == 'seconds' and type(value) is float
                                                 and math.isfinite(value))) or value < 0:
                    raise ValueError(f'{name}/{arm}: invalid {metric}')
                elif counts[metric] is not None:
                    counts[metric] += value
        reports.append(dict(id=name, context=context, runs=results))
    candidate = max(arms)
    status = 'matched' if arms[candidate]['matched'] == len(tasks) else 'mismatch'
    return dict(kind='recorded-trials', status=status, candidate=candidate, arms=arms, tasks=reports)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plan', type=Path)
    try:
        report = compare(parser.parse_args().plan)
        print(json.dumps(report, indent=2, allow_nan=False))
        return 0 if report['status'] == 'matched' else 1
    except (ValueError, OSError, RuntimeError) as exc:
        print(json.dumps({'error': str(exc)}))
        return 2


if __name__ == '__main__':
    sys.exit(main())
