"""Synthetic report behavior checks. Run only in an approved validation window."""

from datetime import datetime, timedelta, timezone
from contextlib import redirect_stdout
import importlib.util
import io
import json
import os
from pathlib import Path
import tempfile
import unittest


MODULE = Path(__file__).resolve().parents[1] / "test_truth.py"
SPEC = importlib.util.spec_from_file_location("test_truth", MODULE)
truth = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(truth)


class TestTruth(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.project = Path(self.temp.name)
        self.now = datetime.now(timezone.utc)
        self.start = (self.now - timedelta(seconds=5)).isoformat()
        self.end = (self.now + timedelta(seconds=1)).isoformat()

    def write(self, text, name="TEST-example.xml"):
        path = self.project / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def evaluate(self, *reports, exit_code=0, targets=None):
        return truth.evaluate(self.project, reports, "synthetic command", "synthetic environment",
                              "synthetic-v1", self.start, self.end, exit_code, targets)

    def test_real_junit_case_supports_pass(self):
        report = self.write('<testsuite tests="1" failures="0" errors="0" skipped="0">'
                            '<testcase name="a"/></testsuite>')
        result = self.evaluate(report)
        self.assertEqual("passed", result["status"])
        self.assertEqual(1, result["executed_cases"])
        self.assertFalse(result["scope_complete"])

    def test_failure_is_not_hidden_by_exit_zero(self):
        report = self.write('<testsuite tests="1" failures="1"><testcase name="a">'
                            '<failure message="red"/></testcase></testsuite>')
        self.assertEqual("failed", self.evaluate(report)["status"])

    def test_summary_without_claimed_testcases_is_blocked(self):
        report = self.write('<testsuite tests="8" failures="0"/>')
        self.assertEqual("blocked", self.evaluate(report)["status"])

    def test_empty_or_missing_reports_are_not_run(self):
        self.assertEqual("not-run", self.evaluate()["status"])
        report = self.write('<testsuite tests="0"/>')
        self.assertEqual("not-run", self.evaluate(report)["status"])

    def test_skip_prevents_whole_scope_pass(self):
        report = self.write('<testsuite tests="2" skipped="1"><testcase name="a"/>'
                            '<testcase name="b"><skipped/></testcase></testsuite>')
        result = self.evaluate(report)
        self.assertEqual("not-run", result["status"])
        self.assertEqual(1, result["executed_cases"])

    def test_nested_summaries_count_once(self):
        report = self.write('<testsuites tests="1"><testsuite tests="1">'
                            '<testcase name="a"/></testsuite></testsuites>')
        self.assertEqual(1, self.evaluate(report)["counts"]["total"])

    def test_disabled_case_attribute_does_not_pass(self):
        report = self.write('<testsuite tests="1"><testcase name="a" status="notrun" '
                            'result="suppressed"/></testsuite>')
        self.assertEqual("not-run", self.evaluate(report)["status"])

    def test_unaccounted_disabled_case_or_suite_error_is_blocked(self):
        for extra in (' disabled="1"', ''):
            with self.subTest(extra=extra):
                error = '' if extra else '<error message="setup"/>'
                report = self.write('<testsuite tests="1"' + extra + '>'
                                    '<testcase name="a"/>' + error + '</testsuite>')
                self.assertEqual("blocked", self.evaluate(report)["status"])

    def test_duplicate_paths_or_copied_reports_are_blocked(self):
        report = self.write('<testsuite tests="1"><testcase name="a"/></testsuite>')
        copy = self.write(report.read_text(encoding="utf-8"), "copy.xml")
        self.assertEqual("blocked", self.evaluate(report, report)["status"])
        self.assertEqual("blocked", self.evaluate(report, copy)["status"])

    def test_stale_report_is_blocked(self):
        report = self.write('<testsuite><testcase name="a"/></testsuite>')
        old = (self.now - timedelta(days=1)).timestamp()
        os.utime(report, (old, old))
        self.assertEqual("blocked", self.evaluate(report)["status"])

    def test_later_report_is_blocked(self):
        report = self.write('<testsuite><testcase name="a"/></testsuite>')
        future = (self.now + timedelta(minutes=1)).timestamp()
        os.utime(report, (future, future))
        self.assertEqual("blocked", self.evaluate(report)["status"])

    def test_bad_xml_and_entity_input_are_blocked_without_echo(self):
        for text in ('<testsuite>', '<!DOCTYPE x [<!ENTITY secret "hidden">]><testsuite/>'):
            with self.subTest(text=text[:10]):
                report = self.write(text)
                result = self.evaluate(report)
                self.assertEqual("blocked", result["status"])
                self.assertNotIn("hidden", str(result))

    def test_project_config_is_not_a_report(self):
        report = self.write('<project/>', "pom.xml")
        self.assertEqual("blocked", self.evaluate(report)["status"])

    def test_report_cannot_escape_selected_project(self):
        with tempfile.TemporaryDirectory() as other:
            report = Path(other) / "TEST-other.xml"
            report.write_text('<testsuite><testcase/></testsuite>', encoding="utf-8")
            self.assertEqual("blocked", self.evaluate(report)["status"])

    def test_nonzero_command_is_not_passed(self):
        report = self.write('<testsuite tests="1"><testcase name="a"/></testsuite>')
        self.assertEqual("failed", self.evaluate(report, exit_code=1)["status"])

    def test_ambiguous_time_is_input_error(self):
        with self.assertRaises(truth.EvidenceError):
            truth.timestamp("2026-10-21T13:00:00")

    def test_trx_pass_and_failed_setup(self):
        for outcome, expected in (("Completed", "passed"), ("Failed", "failed")):
            with self.subTest(outcome=outcome):
                report = self.write('<TestRun xmlns="urn:synthetic"><Results>'
                                    '<UnitTestResult outcome="Passed"/></Results>'
                                    '<ResultSummary outcome="' + outcome + '">'
                                    '<Counters total="1" passed="1" failed="0"/>'
                                    '</ResultSummary></TestRun>', "run.trx")
                self.assertEqual(expected, self.evaluate(report)["status"])

    def test_trx_unknown_or_nested_results_are_not_guessed(self):
        for inner in ('<UnitTestResult outcome="Unknown"/>',
                      '<UnitTestResult outcome="Passed"><InnerResults/></UnitTestResult>'):
            with self.subTest(inner=inner):
                report = self.write('<TestRun><Results>' + inner + '</Results>'
                                    '<ResultSummary outcome="Completed">'
                                    '<Counters total="1" passed="1" failed="0"/>'
                                    '</ResultSummary></TestRun>', "run.trx")
                self.assertEqual("blocked", self.evaluate(report)["status"])

    def test_zero_case_failed_run_keeps_not_run_and_failure_evidence(self):
        report = self.write('<TestRun><Results/><ResultSummary outcome="Failed">'
                            '<Counters total="0" passed="0" failed="0"/>'
                            '</ResultSummary></TestRun>', "empty.trx")
        result = self.evaluate(report, exit_code=1)
        self.assertEqual("not-run", result["status"])
        self.assertTrue(result["command_failed"])

    # --- Round 2: module-aware identity, aggregate copies and scope ---------

    def test_same_name_in_different_modules_is_independent(self):
        # Real Surefire suites carry the module in their name, so bytes differ.
        a = self.write('<testsuite name="svc-a.C"><testcase classname="C" name="a"/></testsuite>',
                       "svc-a/target/surefire-reports/TEST-C.xml")
        b = self.write('<testsuite name="svc-b.C"><testcase classname="C" name="a"/></testsuite>',
                       "svc-b/target/surefire-reports/TEST-C.xml")
        result = self.evaluate(a, b)
        self.assertEqual("passed", result["status"])
        self.assertEqual(2, result["counts"]["total"])

    def test_byte_identical_copy_across_modules_is_still_blocked(self):
        # Identical bytes cannot be told apart from a copied aggregate; stay conservative.
        text = '<testsuite><testcase classname="C" name="a"/></testsuite>'
        a = self.write(text, "svc-a/target/surefire-reports/TEST-C.xml")
        b = self.write(text, "svc-b/target/surefire-reports/TEST-C.xml")
        self.assertEqual("blocked", self.evaluate(a, b)["status"])

    def test_same_module_case_repeated_in_another_report_is_aggregate_copy(self):
        first = self.write('<testsuite><testcase classname="C" name="a"/></testsuite>',
                           "svc-a/target/surefire-reports/TEST-C.xml")
        second = self.write('<testsuite><testcase classname="C" name="a"/>'
                            '<testcase classname="C" name="b"/></testsuite>',
                            "svc-a/target/surefire-reports/TEST-C-run2.xml")
        self.assertEqual("blocked", self.evaluate(first, second)["status"])

    def test_dependency_module_zero_case_does_not_negate_declared_target(self):
        target = self.write('<testsuite tests="1"><testcase name="a"/></testsuite>',
                            "svc-a/target/surefire-reports/TEST-a.xml")
        other = self.write('<testsuite tests="0"/>', "svc-b/target/surefire-reports/TEST-b.xml")
        result = self.evaluate(target, other, targets=["svc-a"])
        self.assertEqual("passed", result["status"])
        self.assertEqual(["svc-b/target/surefire-reports/TEST-b.xml"],
                         [item["path"] for item in result["scope"]["excluded_reports"]])
        self.assertEqual([], result["evidence_gaps"])

    def test_declared_target_with_only_zero_cases_is_not_run(self):
        target = self.write('<testsuite tests="0"/>', "svc-a/target/surefire-reports/TEST-a.xml")
        other = self.write('<testsuite tests="3"><testcase name="x"/><testcase name="y"/>'
                           '<testcase name="z"/></testsuite>',
                           "svc-b/target/surefire-reports/TEST-b.xml")
        self.assertEqual("not-run", self.evaluate(target, other, targets=["svc-a"])["status"])

    def test_declared_target_zero_case_beside_passing_target_is_blocked(self):
        ok = self.write('<testsuite tests="1"><testcase name="a"/></testsuite>',
                        "svc-a/target/surefire-reports/TEST-a.xml")
        empty = self.write('<testsuite tests="0"/>', "svc-a/target/surefire-reports/TEST-empty.xml")
        self.assertEqual("blocked", self.evaluate(ok, empty, targets=["svc-a"])["status"])

    def test_dependency_failure_is_listed_but_does_not_flip_declared_target(self):
        target = self.write('<testsuite tests="1"><testcase name="a"/></testsuite>',
                            "svc-a/target/surefire-reports/TEST-a.xml")
        other = self.write('<testsuite tests="1" failures="1"><testcase name="b">'
                           '<failure message="red"/></testcase></testsuite>',
                           "svc-b/target/surefire-reports/TEST-b.xml")
        result = self.evaluate(target, other, targets=["svc-a"])
        self.assertEqual("passed", result["status"])
        self.assertEqual(1, result["scope"]["excluded_reports"][0]["counts"]["failures"])

    def test_nonzero_exit_still_fails_a_declared_target(self):
        target = self.write('<testsuite tests="1"><testcase name="a"/></testsuite>',
                            "svc-a/target/surefire-reports/TEST-a.xml")
        self.assertEqual("failed", self.evaluate(target, targets=["svc-a"], exit_code=1)["status"])

    def test_declared_target_without_any_report_is_blocked_not_passed(self):
        target = self.write('<testsuite tests="1"><testcase name="a"/></testsuite>',
                            "svc-a/target/surefire-reports/TEST-a.xml")
        result = self.evaluate(target, targets=["svc-a", "svc-c"])
        self.assertEqual("blocked", result["status"])
        self.assertTrue(any("svc-c" in gap for gap in result["evidence_gaps"]))

    def test_declared_targets_with_no_reports_at_all_stay_not_run(self):
        self.assertEqual("not-run", self.evaluate(targets=["svc-a"])["status"])

    def test_undeclared_scope_keeps_zero_case_block(self):
        ok = self.write('<testsuite tests="1"><testcase name="a"/></testsuite>',
                        "svc-a/target/surefire-reports/TEST-a.xml")
        empty = self.write('<testsuite tests="0"/>', "svc-b/target/surefire-reports/TEST-b.xml")
        result = self.evaluate(ok, empty)
        self.assertEqual("blocked", result["status"])
        self.assertFalse(result["scope"]["declared"])

    def test_module_is_the_folder_before_build_output(self):
        self.assertEqual("svc-a", truth.module_of(("svc-a", "target", "surefire-reports", "TEST-a.xml")))
        self.assertEqual("a/b", truth.module_of(("a", "b", "target", "x.xml")))
        self.assertEqual(".", truth.module_of(("TEST-root.xml",)))

    def test_target_module_input_must_be_plain_relative(self):
        for bad in ("../svc", "a//b", "svc/../x"):
            with self.subTest(bad=bad):
                with self.assertRaises(truth.EvidenceError):
                    truth.normalize_module(bad)

    def test_cli_declares_scope_and_keeps_versioned_envelope(self):
        self.write('<testsuite tests="1"><testcase name="a"/></testsuite>',
                   "svc-a/target/surefire-reports/TEST-a.xml")
        output = io.StringIO()
        with redirect_stdout(output):
            code = truth.main(["--project", str(self.project),
                               "--report", "svc-a/target/surefire-reports/TEST-a.xml",
                               "--target-module", "svc-a",
                               "--command", "synthetic", "--environment", "synthetic",
                               "--tool-version", "synthetic-v1", "--started-at", self.start,
                               "--finished-at", self.end, "--exit-code", "0"])
        result = json.loads(output.getvalue())
        self.assertEqual(0, code)
        self.assertTrue(result["scope"]["declared"])
        self.assertEqual("test-truth", result["kind"])

    def test_counts_use_total_and_public_keys_only(self):
        result = self.evaluate(self.write('<testsuite tests="2"><testcase name="a"/><testcase name="b"/></testsuite>'))
        self.assertEqual({"total", "failures", "errors", "skipped"}, set(result["counts"]))
        self.assertEqual({"total", "failures", "errors", "skipped"}, set(result["reports"][0]["counts"]))
        self.assertEqual(2, result["counts"]["total"])

    def test_result_is_identifiable_independently_of_task_facts(self):
        result = self.evaluate()
        self.assertEqual("test-truth", result["kind"])
        self.assertEqual(2, result["format_version"])
        self.assertIsInstance(result["parser_version"], str)
        self.assertNotIn("schema_version", result)

    def test_cli_input_error_has_the_same_versioned_envelope(self):
        output = io.StringIO()
        with redirect_stdout(output):
            code = truth.main(["--project", str(self.project / "missing"),
                               "--command", "synthetic", "--environment", "synthetic",
                               "--tool-version", "synthetic-v1", "--started-at", self.start,
                               "--finished-at", self.end, "--exit-code", "0"])
        result = json.loads(output.getvalue())
        self.assertEqual(2, code)
        self.assertEqual("blocked", result["status"])
        self.assertIsNone(result["counts"])
        self.assertEqual("test-truth", result["kind"])



    def test_jest_vitest_json_pass_skip_fail_and_counter_mismatch(self):
        from datetime import datetime, timedelta, timezone
        now = datetime.now(timezone.utc)
        started = (now - timedelta(seconds=5)).isoformat()
        finished = now.isoformat()
        with tempfile.TemporaryDirectory() as folder:
            project = Path(folder)
            good = project / "test-results/vitest.json"
            good.parent.mkdir(parents=True)
            good.write_text(json.dumps({
                "success": True,
                "numTotalTests": 2,
                "numPassedTests": 2,
                "numFailedTests": 0,
                "numPendingTests": 0,
                "numTodoTests": 0,
                "testResults": [{
                    "name": "src/date.test.ts",
                    "status": "passed",
                    "assertionResults": [
                        {"fullName": "date handles leap year", "status": "passed"},
                        {"fullName": "date handles month end", "status": "passed"},
                    ],
                }],
            }), encoding="utf-8")
            result = truth.evaluate(project, ["test-results/vitest.json"],
                                         "npm run test", "node-22", "vitest-2",
                                         started, finished, 0)
            self.assertEqual("passed", result["status"])
            self.assertEqual({"total": 2, "failures": 0, "errors": 0, "skipped": 0}, result["counts"])

            skipped = project / "test-results/skip.json"
            skipped.write_text(json.dumps({
                "success": True,
                "numTotalTests": 2,
                "numPassedTests": 1,
                "numFailedTests": 0,
                "numPendingTests": 1,
                "testResults": [{
                    "name": "src/date.test.ts",
                    "status": "passed",
                    "assertionResults": [
                        {"fullName": "case 1", "status": "passed"},
                        {"fullName": "case 2", "status": "pending"},
                    ],
                }],
            }), encoding="utf-8")
            skip_res = truth.evaluate(project, ["test-results/skip.json"],
                                           "npm run test", "node-22", "vitest-2",
                                           started, finished, 0)
            self.assertEqual("not-run", skip_res["status"])

            bad_counters = project / "test-results/mismatch.json"
            bad_counters.write_text(json.dumps({
                "success": True,
                "numTotalTests": 5,
                "numPassedTests": 5,
                "numFailedTests": 0,
                "testResults": [{"name": "a.test.ts", "status": "passed", "assertionResults": []}],
            }), encoding="utf-8")
            bad_res = truth.evaluate(project, ["test-results/mismatch.json"],
                                          "npm run test", "node-22", "vitest-2",
                                          started, finished, 0)
            self.assertEqual("blocked", bad_res["status"])

            pkg = project / "package.json"
            pkg.write_text("{}", encoding="utf-8")
            cfg_res = truth.evaluate(project, ["package.json"],
                                          "npm run test", "node-22", "vitest-2",
                                          started, finished, 0)
            self.assertEqual("blocked", cfg_res["status"])


if __name__ == "__main__":
    unittest.main()
