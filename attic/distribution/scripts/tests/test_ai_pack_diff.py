"""Read-only content preview; pure snapshots/mocked CLI, no host or business writes."""

import copy
import io
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import export_ai_pack as cli


class ContentDiffTests(unittest.TestCase):
    def preview(self, changes):
        return cli.content_diff({"changes": changes})

    def test_create_update_remove_and_stable_order(self):
        rows = self.preview({"z": (b"gone\n", None), "a": (None, b"new\n"), "m": (b"old\n", b"changed\n")})
        self.assertEqual(["a", "m", "z"], [x["path"] for x in rows])
        self.assertIn("+new", rows[0]["text"])
        self.assertIn("-old", rows[1]["text"])
        self.assertIn("+changed", rows[1]["text"])
        self.assertIn("-gone", rows[2]["text"])
        self.assertEqual("missing", rows[0]["before"]["kind"])
        self.assertEqual(cli.ai_pack.sha(b"changed\n"), rows[1]["after"]["sha256"])

    def test_symlink_target_is_text_never_followed(self):
        with patch("pathlib.Path.read_bytes", side_effect=AssertionError("No filesystem reads")):
            row = self.preview({".claude/skills/example": (None, "../../.ai-workflow/skills/example")})[0]
        self.assertEqual("symlink", row["after"]["kind"])
        self.assertIn("+symlink -> ../../.ai-workflow/skills/example", row["text"])

    def test_snapshot_is_not_mutated_or_reread(self):
        changes = {"example": (b"before", b"after")};original = copy.deepcopy(changes)
        with patch("builtins.open", side_effect=AssertionError("No file opens")):
            first = self.preview(changes);second = self.preview(changes)
        self.assertEqual(original, changes)
        self.assertEqual(first, second)

    def test_binary_and_non_utf8_are_summaries(self):
        for data in (b"\x00binary", b"\xff"):
            with self.subTest(data=data):
                row = self.preview({"asset": (None, data)})[0]
                self.assertEqual("binary-or-non-utf8", row["omitted"])
                self.assertEqual("", row["text"])
                self.assertEqual(cli.ai_pack.sha(data), row["after"]["sha256"])

    def test_large_input_is_explicitly_omitted(self):
        with patch.object(cli, "MAX_DIFF_INPUT_BYTES", 8):
            row = self.preview({"large": (None, b"long resource")})[0]
        self.assertEqual("input-size-limit", row["omitted"])
        self.assertEqual(13, row["after"]["bytes"])

    def test_file_and_total_output_limits_are_utf8_safe(self):
        with patch.object(cli, "MAX_DIFF_FILE_BYTES", 20), patch.object(cli, "MAX_DIFF_TOTAL_BYTES", 25):
            rows = self.preview({str(i): (None, ("中" * 20 + "\n").encode()) for i in range(6)})
        self.assertLessEqual(sum(len(x["text"].encode()) for x in rows), 25)
        self.assertTrue(rows[0]["truncated"])
        self.assertTrue(any(x["omitted"] == "total-output-limit" for x in rows))
        self.assertTrue(all(len(x["text"].encode()) <= 20 for x in rows))

    def test_missing_final_newline_is_visible(self):
        row = self.preview({"example": (b"old", b"new\n")})[0]
        self.assertIn("-old\n\\ No newline at end of file\n+new\n", row["text"])

    def test_empty_plan(self):
        self.assertEqual([], self.preview({}))

    def test_cli_diff_is_opt_in_and_never_applies(self):
        plan = {"changes": {"example": (None, b"new\n")}}
        with patch.object(cli.ai_pack, "plan_export", return_value=plan), \
             patch.object(cli.ai_pack, "plan_summary", return_value={"changedFiles": 1}), \
             patch.object(cli.ai_pack, "apply_plan", side_effect=AssertionError("No writes")):
            for enabled in (False, True):
                with self.subTest(enabled=enabled), patch("sys.stdout", new_callable=io.StringIO) as stream:
                    code = cli.main(["plan", "--repo", "synthetic"] + (["--diff"] if enabled else []))
                    result = json.loads(stream.getvalue())
                self.assertEqual(0, code)
                self.assertFalse(result["applied"])
                self.assertEqual(enabled, "contentDiff" in result)

    def test_diff_does_not_bypass_plan_failure(self):
        with patch.object(cli.ai_pack, "plan_export", side_effect=ValueError("Unowned file collision")), \
             patch("sys.stdout", new_callable=io.StringIO) as stream:
            code = cli.main(["plan", "--repo", "synthetic", "--diff"])
            result = json.loads(stream.getvalue())
        self.assertEqual(2, code)
        self.assertFalse(result["applied"])
        self.assertNotIn("contentDiff", result)

    def test_diff_flag_is_not_accepted_for_apply_or_check(self):
        for command in ("apply", "check"):
            with self.subTest(command=command), patch("sys.stderr", new_callable=io.StringIO), self.assertRaises(SystemExit) as raised:
                cli.main([command, "--repo", "synthetic", "--diff"])
            self.assertEqual(2, raised.exception.code)


if __name__ == "__main__":
    unittest.main()
