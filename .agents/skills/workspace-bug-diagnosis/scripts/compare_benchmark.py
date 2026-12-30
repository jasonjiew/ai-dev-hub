"""Check already recorded alternating end-to-end timings for equivalent work."""
import argparse
import json
import math
from pathlib import Path
from statistics import median
import sys


def compare(data):
    expected = data.get('expected') if isinstance(data, dict) else None
    if (not isinstance(expected, dict) or type(expected.get('units')) is not int
            or expected['units'] <= 0 or not isinstance(expected.get('result'), str)
            or not expected['result'].strip()):
        raise ValueError('declare expected positive units and an independent result ID')
    samples = data.get('samples')
    if not isinstance(samples, list) or len(samples) < 10 or len(samples) % 2:
        raise ValueError('need at least five alternating pairs')
    timings = {'A': [], 'B': []}
    previous = None
    for index, sample in enumerate(samples, 1):
        arm = sample.get('arm') if isinstance(sample, dict) else None
        if arm not in ('A', 'B') or arm == previous:
            raise ValueError(f'sample {index}: expected alternating A and B')
        previous = arm
        if (type(sample.get('errors')) is not int or sample['errors'] != 0
                or type(sample.get('units')) is not int or sample['units'] != expected['units']
                or sample.get('result') != expected['result']):
            raise ValueError(f'sample {index}: work, output or error count differs')
        ms = sample.get('ms')
        if type(ms) not in (float, int) or not math.isfinite(ms) or ms <= 0:
            raise ValueError(f'sample {index}: expected positive elapsed milliseconds')
        timings[arm].append(ms)
    stats = {arm: dict(median_ms=median(values), range_ms=[min(values), max(values)])
             for arm, values in timings.items()}
    a, b = timings['A'], timings['B']
    status = 'lower' if max(b) < min(a) else 'higher' if min(b) > max(a) else 'inconclusive'
    reduction = 100 * (stats['A']['median_ms'] - stats['B']['median_ms']) / stats['A']['median_ms']
    return dict(status=status, pairs=len(a), reduction_pct=round(reduction, 2), **stats)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', type=Path)
    try:
        report = compare(json.loads(parser.parse_args().file.read_text(encoding='utf-8-sig')))
        print(json.dumps(report, allow_nan=False))
        return 0 if report['status'] == 'lower' else 1
    except (OSError, ValueError, OverflowError) as exc:
        print(json.dumps({'error': str(exc)}))
        return 2


if __name__ == '__main__':
    sys.exit(main())
