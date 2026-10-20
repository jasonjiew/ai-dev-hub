"""Maintainer-only deterministic rule-pack export; no install/network/Git writes.

init prints a config unless --write is explicit. plan/check never write. apply is
an explicit writer: review the plan, task scope and branch before running it.
"""

import argparse
import difflib
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
import ai_pack


MAX_DIFF_INPUT_BYTES = 128 * 1024
MAX_DIFF_FILE_BYTES = 16 * 1024
MAX_DIFF_TOTAL_BYTES = 128 * 1024


def content_diff(plan):
    """Bounded review-only diff of the validated in-memory plan; never reads paths.

    Hashes describe raw snapshot bytes (link hashes describe target text), not
    the pack's normalized integrity policy. This preview is not an apply patch.
    """
    rows, budget = [], MAX_DIFF_TOTAL_BYTES
    for name, (before, after) in sorted(plan["changes"].items()):
        def describe(value):
            data = value.encode("utf-8") if isinstance(value, str) else value
            return {"kind": "missing" if value is None else "symlink" if isinstance(value, str) else "file",
                    "bytes": 0 if data is None else len(data),
                    "sha256": None if data is None else ai_pack.sha(data)}

        row = {"path": name, "before": describe(before), "after": describe(after),
               "text": "", "omitted": None, "truncated": False}
        values = [value.encode("utf-8") if isinstance(value, str) else value or b"" for value in (before, after)]
        if any(len(value) > MAX_DIFF_INPUT_BYTES for value in values):
            row["omitted"] = "input-size-limit"
        elif budget == 0:
            row["omitted"] = "total-output-limit"
        else:
            try:
                parts = [value.decode("utf-8") for value in values]
                if any("\x00" in part for part in parts):
                    raise UnicodeError("Binary data")
                for index, value in enumerate((before, after)):
                    if isinstance(value, str):
                        parts[index] = "symlink -> " + parts[index] + "\n"
                lines = difflib.unified_diff(parts[0].splitlines(keepends=True), parts[1].splitlines(keepends=True),
                                             fromfile="a/" + name, tofile="b/" + name)
                rendered = "".join(line if line.endswith("\n") else line + "\n\\ No newline at end of file\n"
                                   for line in lines).encode("utf-8")
                limit = min(budget, MAX_DIFF_FILE_BYTES)
                row["truncated"] = len(rendered) > limit
                row["text"] = rendered[:limit].decode("utf-8", errors="ignore")
                budget -= len(row["text"].encode("utf-8"))
            except UnicodeError:
                row["omitted"] = "binary-or-non-utf8"
        rows.append(row)
    return rows


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for command in ("init", "plan", "check", "apply"):
        sub = commands.add_parser(command)
        sub.add_argument("--repo", type=Path, required=True, help="Exact target Git worktree root")
        sub.add_argument("--source-root", type=Path, default=ai_pack.ROOT, help="Trusted framework source checkout")
        sub.add_argument("--allow-dirty-source", action="store_true", help="Disposable rehearsals only; marks lock unreleased")
        if command == "init":
            sub.add_argument("--repository-id", required=True)
            sub.add_argument("--profile", required=True)
            sub.add_argument("--targets", nargs="+", choices=sorted(ai_pack.TARGETS), required=True)
            sub.add_argument("--write", action="store_true", help="Create ai-workflow.json; never overwrite an existing file")
        else:
            sub.add_argument("--update-ref", action="store_true", help="Explicitly propose/apply only framework.ref = this source HEAD")
            if command == "plan":
                sub.add_argument("--diff", action="store_true", help="Include bounded content previews; no file writes")
    args = parser.parse_args(argv)
    try:
        if args.command == "init":
            result = ai_pack.init_config(args.source_root, args.repo, args.repository_id, args.profile,
                                         args.targets, args.write, args.allow_dirty_source)
            code = 0
        else:
            plan = ai_pack.plan_export(args.source_root, args.repo, args.allow_dirty_source, args.update_ref)
            result = ai_pack.plan_summary(plan)
            if args.command == "plan" and args.diff:
                result["contentDiff"] = content_diff(plan)
            if args.command == "apply":
                ai_pack.apply_plan(plan)
                result["applied"] = True
            else:
                result["applied"] = False
            code = 1 if args.command == "check" and plan["changes"] else 0
    except (OSError, ValueError, KeyError, TypeError, UnicodeError) as exc:
        result, code = {"error": str(exc), "applied": False}, 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
