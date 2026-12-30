"""Read-only exact comparison of two single-frame 8-bit PNG screenshots."""
import argparse
from functools import reduce
import json
from pathlib import Path
import sys


def compare(baseline, current):
    if baseline.samefile(current):
        raise ValueError('baseline and candidate must be distinct files')
    try:
        from PIL import Image, ImageChops
    except ImportError as exc:
        raise ValueError('Pillow unavailable, use the project screenshot comparator') from exc

    def rgba(path):
        try:
            with path.open('rb') as source:
                # IHDR bit depth follows the PNG signature, chunk header and width/height.
                depth = source.read(25)[24:25]
                source.seek(0)
                with Image.open(source, formats=['PNG']) as image:
                    if depth != bytes([8]) or image.is_animated:
                        raise ValueError('expected a single-frame 8-bit PNG')
                    return image.convert('RGBA')
        except Image.DecompressionBombError as exc:
            raise ValueError('PNG exceeds the decoder size limit') from exc

    with rgba(baseline) as a, rgba(current) as b:
        if a.size != b.size:
            return dict(status='size_mismatch', baseline=a.size, current=b.size)
        # Include RGB changes even when the alpha channel is identical.
        mask = reduce(ImageChops.lighter, ImageChops.difference(a, b).split())
        changed = a.width * a.height - mask.histogram()[0]
        return dict(status='different' if changed else 'matched', size=a.size,
                    different_pixels=changed, bbox=mask.getbbox())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('baseline', type=Path)
    parser.add_argument('current', type=Path)
    args = parser.parse_args()
    try:
        report = compare(args.baseline, args.current)
        print(json.dumps(report))
        return 0 if report['status'] == 'matched' else 1
    except (OSError, ValueError, SyntaxError) as exc:
        print(json.dumps({'error': str(exc)}))
        return 2


if __name__ == '__main__':
    sys.exit(main())
