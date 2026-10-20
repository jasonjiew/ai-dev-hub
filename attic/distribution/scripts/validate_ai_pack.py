"""Read-only repository pack validation: never repairs a lock or runs tools.

Exit 0 = integrity/shape consistent, not authorization or runtime acceptance.
Exit 1 = drift/invalid package. Exit 2 = input/I/O failure. --frozen additionally
rejects an explicitly unreleased/dirty source declaration; not a signature check.
"""

import argparse
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
import ai_pack


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--frozen", action="store_true")
    args = parser.parse_args(argv)
    try:
        result = ai_pack.validate_pack(args.repo, frozen=args.frozen)
        code = 0
    except (ValueError, KeyError, TypeError, UnicodeError) as exc:
        result, code = {"integrity": "failed", "error": str(exc)}, 1
    except OSError as exc:
        result, code = {"integrity": "blocked", "error": str(exc)}, 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
