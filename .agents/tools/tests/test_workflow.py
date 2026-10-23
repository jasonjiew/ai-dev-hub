"""Synthetic regression of evidence semantics; no child repository access."""

import copy
from datetime import datetime, timedelta, timezone
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

SCRIPT = Path(__file__).resolve().parents[1] / "workflow.py"
spec = importlib.util.spec_from_file_location("workflow", SCRIPT)
workflow = importlib.util.module_from_spec(spec)
spec.loader.exec_module(workflow)


def base():
    facts = workflow.load_json(workflow.ROOT / "workflows/templates/task-facts.json")
    facts["extensions"] = {}
    return facts


def runtime_facts():
    facts = base()
    facts["sources"] = [{"id": "E1", "type": "execution", "locator": "synthetic test result", "sha256": None}]
    facts["checks"] = [{"id": "C1", "kind": "runtime", "status": "passed", "version": "synthetic-v1",
                        "environment": "synthetic", "method": "synthetic regression", "exit_code": 0,
                        "executed_cases": 1, "source_ids": ["E1"], "reason": None,
                        "case_counts": {"total": 1, "failures": 0, "errors": 0, "skipped": 0}}]
    facts["delivery"]["runtime_checks"] = {"status": "passed", "check_ids": ["C1"], "reason": None}
    return facts


def report_facts(mode="draft"):
    facts = base()
    facts["routing"]["report_mode"] = mode
    facts["sources"] = [{"id": "E1", "type": "approval", "locator": "synthetic approval", "sha256": None}]
    facts["incident"] = {
        "actual_impact": "confirmed", "impact_source_ids": ["E1"],
        "nacc": {"status": "unknown", "authority": None, "source_ids": []},
        "report_scope": {"status": "unknown", "text": None, "source_ids": []},
        "metadata": {"report_no": None, "report_date": None, "author": None, "reviewer": None, "approver": None},
        "approvals": [], "timeline": []}
    return facts


def final_facts():
    facts = report_facts("final")
    incident = facts["incident"]
    incident["nacc"] = {"status": "confirmed", "authority": "synthetic quality manager", "source_ids": ["E1"]}
    incident["report_scope"] = {"status": "confirmed", "text": "synthetic confirmed scope", "source_ids": ["E1"]}
    incident["metadata"] = {"report_no": "SYNTHETIC-001", "report_date": "2000-01-01",
                            "author": "A", "reviewer": "B", "approver": "C"}
    incident["site"] = {"version": "synthetic onsite v1", "environment": "synthetic customer site", "source_ids": ["E1"]}
    incident["timeline"] = [{"event": "discovered", "value": "2000-01-01", "source_ids": ["E1"]}]
    incident["approvals"] = [{"role": role, "person": incident["metadata"][role], "source_ids": ["E1"]}
                             for role in ("author", "reviewer", "approver")]
    for stage in ("static_checks", "runtime_checks", "deployment", "customer_recovery"):
        facts["delivery"][stage] = {"status": "not-applicable", "check_ids": [], "reason": "Synthetic archival scenario; no software action"}
    return facts


TRUTH = Path(__file__).resolve().parents[1] / "test_truth.py"
TRUTH_SPEC = importlib.util.spec_from_file_location("test_truth", TRUTH)
truth = importlib.util.module_from_spec(TRUTH_SPEC)
TRUTH_SPEC.loader.exec_module(truth)
SCOPE = {"role": "provider", "authority": "synthetic user quote", "prohibited": ["push"]}


def repo(path):
    return {"path": path, "head": None, "base": None, "diff_scope": None}


def repo_stages(runtime, runtime_ids=(), reason="not in scope"):
    stages = {name: {"status": "not-run", "check_ids": [], "reason": "not in scope"}
              for name in ("static_checks", "runtime_checks", "deployment", "customer_recovery")}
    stages["runtime_checks"] = {"status": runtime, "check_ids": list(runtime_ids), "reason": reason}
    return stages


class FactsTests(unittest.TestCase):
    def assert_rejected(self, facts, message):
        self.assertTrue(any(message in x for x in workflow.validate_facts(facts)), message)

    def test_eight_scenarios_can_use_lightweight_contract(self):
        for scenario in ("feature", "bug", "security-remediation", "research", "refactor",
                         "integration", "document-maintenance", "training"):
            with self.subTest(scenario=scenario):
                facts = base()
                facts["routing"]["scenario"] = scenario
                self.assertEqual([], workflow.validate_facts(facts))

    def test_unapproved_draft_is_allowed_but_final_is_rejected(self):
        facts = report_facts()
        self.assertEqual([], workflow.validate_facts(facts))
        facts["routing"]["report_mode"] = "final"
        self.assert_rejected(facts, "NACC decision")
        self.assert_rejected(facts, "approval evidence")

    def test_impact_is_not_inferred_from_report_request(self):
        facts = report_facts()
        facts["incident"]["actual_impact"] = "unknown"
        self.assert_rejected(facts, "actual impact")

    def test_complete_final_requires_no_blocking_open_todo(self):
        facts = final_facts()
        self.assertEqual([], workflow.validate_facts(facts))
        facts["todos"] = [{"id": "T1", "text": "Missing recovery evidence", "owner": None,
                           "due": None, "status": "open", "blocks_final": True, "source_ids": []}]
        self.assert_rejected(facts, "blocking TODO")
        facts["todos"][0]["status"] = "closed"
        self.assert_rejected(facts, "closed without evidence")

    def test_approval_person_must_match_metadata(self):
        facts = final_facts()
        facts["incident"]["approvals"][1]["person"] = "Other"
        self.assert_rejected(facts, "metadata/approval mismatch")

    def test_unfinished_formal_report_needs_approved_follow_up(self):
        facts = final_facts()
        facts["delivery"]["customer_recovery"]["status"] = "not-run"
        facts["delivery"]["customer_recovery"]["reason"] = "Customer has not replied"
        self.assert_rejected(facts, "approved follow-up evidence")
        facts["todos"] = [{"id": "T1", "text": "Obtain customer recovery confirmation", "owner": "A",
                           "due": "2000-01-02", "status": "open", "blocks_final": False, "source_ids": []}]
        facts["incident"]["remaining_work_approval"] = {"authority": "C", "source_ids": ["E1"],
                                                       "follow_up": [{"stage": "customer_recovery", "todo_id": "T1"}]}
        self.assertEqual([], workflow.validate_facts(facts))
        self.assertEqual("not-run", facts["delivery"]["customer_recovery"]["status"])

    def test_final_missing_site_version_cannot_be_bypassed_by_signatures(self):
        facts = final_facts()
        del facts["incident"]["site"]
        facts["incident"]["timeline"] = []
        self.assert_rejected(facts, "actual site version")
        self.assert_rejected(facts, "actual site timeline")

    def test_approval_must_cover_each_unfinished_stage_with_open_work(self):
        facts = final_facts()
        for stage in ("runtime_checks", "customer_recovery"):
            facts["delivery"][stage] = {"status": "not-run", "check_ids": [], "reason": "pending"}
        facts["todos"] = [{"id": "T1", "text": "follow up", "owner": "A", "due": "2000-01-02",
                           "status": "open", "blocks_final": False, "source_ids": []}]
        facts["incident"]["remaining_work_approval"] = {"authority": "C", "source_ids": ["E1"],
                                                       "follow_up": [{"stage": "customer_recovery", "todo_id": "T1"}]}
        self.assert_rejected(facts, "cover every unfinished stage")
        facts["incident"]["remaining_work_approval"]["follow_up"].append({"stage": "runtime_checks", "todo_id": "T1"})
        facts["todos"][0].update(status="closed", source_ids=["E1"])
        self.assert_rejected(facts, "open TODO")

    def test_git_time_is_not_site_time_and_invalid_time_is_not_a_fact(self):
        facts = report_facts()
        facts["sources"][0]["type"] = "git"
        facts["incident"]["timeline"] = [{"event": "incident-onset", "value": "2000-01-01", "source_ids": ["E1"]}]
        self.assert_rejected(facts, "Git metadata cannot")
        facts["incident"]["timeline"][0]["value"] = "2000-02-30"
        self.assert_rejected(facts, "real ISO date")

    def test_duplicate_json_keys_are_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "ambiguous.json"
            path.write_text('{"status":"failed","status":"passed"}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Duplicate JSON key"):
                workflow.load_json(path)

    def test_fractional_site_times_keep_original_precision(self):
        facts = report_facts()
        for value in ("2000-01-01T09:00:00.123+08:00", "2000-01-01T09:00:00.123456Z"):
            with self.subTest(value=value):
                facts["incident"]["timeline"] = [{"event": "discovered", "value": value, "source_ids": ["E1"]}]
                self.assertEqual([], workflow.validate_facts(facts))
                self.assertEqual(value, facts["incident"]["timeline"][0]["value"])

    def test_zero_or_skipped_only_tests_cannot_pass(self):
        facts = runtime_facts()
        for total, skipped in ((0, 0), (9, 9)):
            with self.subTest(total=total):
                facts["checks"][0]["executed_cases"] = 0
                facts["checks"][0]["case_counts"].update(total=total, skipped=skipped)
                self.assert_rejected(facts, "zero/unknown executed cases")

    def test_passed_with_skipped_cases_is_rejected(self):
        facts = runtime_facts()
        facts["checks"][0]["executed_cases"] = 2
        facts["checks"][0]["case_counts"].update(total=3, skipped=1)
        self.assert_rejected(facts, "passed with skipped cases")

    def test_test_failure_ignored_by_build_is_not_passed(self):
        facts = runtime_facts()
        facts["checks"][0]["case_counts"]["failures"] = 1
        self.assert_rejected(facts, "failures/errors cannot be passed")

    def test_document_qa_cannot_promote_runtime(self):
        facts = runtime_facts()
        facts["checks"][0]["kind"] = "document"
        self.assert_rejected(facts, "wrong check kind")

    def test_failed_check_cannot_be_hidden_from_stage(self):
        facts = runtime_facts()
        failure = copy.deepcopy(facts["checks"][0])
        failure.update(id="C2", status="failed", exit_code=1)
        facts["checks"].append(failure)
        self.assert_rejected(facts, "not a selected subset")
        facts["delivery"]["runtime_checks"]["check_ids"].append("C2")
        self.assert_rejected(facts, "cannot promote")

    def test_not_run_cannot_have_execution_result(self):
        facts = runtime_facts()
        facts["checks"][0]["status"] = "not-run"
        facts["checks"][0]["reason"] = "prohibited"
        facts["checks"][0]["case_counts"] = None
        self.assert_rejected(facts, "unexecuted state has executed cases")
        self.assert_rejected(facts, "not-run has an exit code")

    def test_partial_run_with_observed_counts_is_not_run_and_consistent(self):
        facts = runtime_facts()
        facts["checks"][0].update(status="not-run", reason="2 of 3 executed, 1 skipped", executed_cases=2,
                                  exit_code=0, case_counts={"total": 3, "failures": 0, "errors": 0, "skipped": 1})
        facts["delivery"]["runtime_checks"] = {"status": "not-run", "check_ids": ["C1"], "reason": "partial"}
        self.assertEqual([], workflow.validate_facts(facts))
        facts["checks"][0]["executed_cases"] = 3
        self.assertTrue(workflow.validate_facts(facts))

    def test_repositories_need_mapped_checks_or_reason(self):
        facts = runtime_facts()
        facts["repositories"] = [repo("repo-a"), repo("repo-b")]
        facts["extensions"] = {"repository_scopes": {"repo-a": dict(SCOPE), "repo-b": dict(SCOPE)},
                               "check_repositories": {"C1": "repo-a"},
                               "repository_delivery": {"repo-a": repo_stages("passed", ["C1"], None),
                                                       "repo-b": repo_stages("not-run")}}
        self.assert_rejected(facts, "repository repo-b: no check mapped")
        facts["extensions"]["repository_scopes"]["repo-b"]["no_check_reason"] = "shared library checked via repo-a"
        self.assert_rejected(facts, "runtime_checks: status must equal the repository aggregate (not-run)")
        facts["extensions"]["repository_delivery"]["repo-b"] = repo_stages("not-applicable")
        self.assertEqual([], workflow.validate_facts(facts))

    def test_global_stage_cannot_pass_while_a_repository_is_not_run(self):
        facts = runtime_facts()
        facts["repositories"] = [repo("repo-a"), repo("repo-b")]
        facts["extensions"] = {"repository_scopes": {"repo-a": dict(SCOPE), "repo-b": dict(SCOPE)},
                               "check_repositories": {"C1": "repo-a"},
                               "repository_delivery": {"repo-a": repo_stages("passed", ["C1"], None),
                                                       "repo-b": repo_stages("not-run")}}
        facts["extensions"]["repository_scopes"]["repo-b"]["no_check_reason"] = "shared library"
        self.assert_rejected(facts, "runtime_checks: status must equal the repository aggregate (not-run)")

    def test_repository_stage_check_must_belong_to_that_repository(self):
        facts = runtime_facts()
        facts["repositories"] = [repo("repo-a"), repo("repo-b")]
        facts["extensions"] = {"repository_scopes": {"repo-a": dict(SCOPE), "repo-b": dict(SCOPE)},
                               "check_repositories": {"C1": "repo-a"},
                               "repository_delivery": {"repo-a": repo_stages("passed", ["C1"], None),
                                                       "repo-b": repo_stages("passed", ["C1"], None)}}
        self.assert_rejected(facts, "belongs to another repository")

    def test_observed_counts_need_execution_source(self):
        facts = runtime_facts()
        facts["checks"][0].update(status="not-run", reason="partial", executed_cases=2, exit_code=0,
                                  case_counts={"total": 3, "failures": 0, "errors": 0, "skipped": 1},
                                  version=None, environment=None, method=None, source_ids=[])
        facts["delivery"]["runtime_checks"] = {"status": "not-run", "check_ids": ["C1"], "reason": "partial"}
        self.assert_rejected(facts, "executed result needs version/environment/method/sources")
        facts["checks"][0].update(version="v1", environment="env", method="cmd", source_ids=["E1"])
        facts["sources"][0]["type"] = "document"
        self.assert_rejected(facts, "observed case counts need an execution source")

    def test_repository_scope_shape_is_enforced(self):
        facts = runtime_facts()
        facts["repositories"] = [repo("repo-a")]
        facts["extensions"] = {"repository_scopes": {"repo-a": "anything"}, "check_repositories": {"C1": "repo-a"}}
        self.assert_rejected(facts, "repository_scopes.repo-a: expected")
        facts["extensions"]["repository_scopes"] = {"repo-a": dict(SCOPE, prohibited="push")}
        self.assert_rejected(facts, "prohibited: expected")
        facts["extensions"]["repository_scopes"] = {}
        self.assert_rejected(facts, "exactly one entry per repositories")

    def test_repository_mapping_rejects_unknown_check_and_duplicate_path(self):
        facts = runtime_facts()
        facts["repositories"] = [repo("repo-a"), repo("repo-a")]
        facts["extensions"] = {"repository_scopes": {"repo-a": dict(SCOPE)}, "check_repositories": {"C9": "repo-a"}}
        self.assert_rejected(facts, "duplicate path")
        facts["repositories"] = [repo("repo-a")]
        self.assert_rejected(facts, "check_repositories C9: unknown check")

    def test_parser_output_maps_to_facts_without_loss(self):
        cases = (
            ('<testsuite tests="3"><testcase name="x"/><testcase name="y"/><testcase name="z"><skipped/></testcase></testsuite>', "not-run"),
            ('<testsuite tests="2"><testcase name="x"/><testcase name="y"/></testsuite>', "passed"),
        )
        for xml, expected in cases:
            with self.subTest(expected=expected), tempfile.TemporaryDirectory() as tmp:
                project = Path(tmp)
                report = project / "svc/target/surefire-reports/TEST-a.xml"
                report.parent.mkdir(parents=True)
                report.write_text(xml, encoding="utf-8")
                now = datetime.now(timezone.utc)
                out = truth.evaluate(project, [report], "synthetic command", "synthetic environment",
                                     "synthetic-v1", (now - timedelta(seconds=5)).isoformat(),
                                     (now + timedelta(seconds=1)).isoformat(), 0, None)
                self.assertEqual(expected, out["status"])
                facts = runtime_facts()
                facts["checks"][0].update(status=out["status"], reason=out["reason"],
                                          executed_cases=out["executed_cases"], exit_code=out["exit_code"],
                                          version="synthetic-code-revision", environment=out["environment"],
                                          method=out["command"], case_counts=out["counts"])
                facts["delivery"]["runtime_checks"] = {"status": out["status"], "check_ids": ["C1"],
                                                       "reason": out["reason"]}
                self.assertEqual([], workflow.validate_facts(facts))

    def test_version_and_evidence_are_required_for_passed(self):
        facts = runtime_facts()
        facts["checks"][0]["version"] = None
        facts["checks"][0]["source_ids"] = ["Missing"]
        self.assert_rejected(facts, "executed result needs")
        self.assert_rejected(facts, "unknown source")

    def test_ids_and_calendar_dates_are_checked(self):
        facts = runtime_facts()
        facts["sources"].append(copy.deepcopy(facts["sources"][0]))
        self.assert_rejected(facts, "duplicate IDs")
        facts["date"] = "2026-02-30"
        self.assert_rejected(facts, "invalid calendar date")

    def test_legacy_placeholder_is_rejected_when_local_exclusions_exist(self):
        facts = runtime_facts()
        facts["sources"][0]["locator"] = "synthetic-legacy-placeholder.md#result"
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "evidence").mkdir()
            (root / "evidence/legacy-exclusions.json").write_text(
                json.dumps({"exclusions": [{"path": "synthetic-legacy-placeholder.md"}]}), encoding="utf-8")
            with mock.patch.object(workflow, "ROOT", root):
                self.assert_rejected(facts, "excluded legacy")

    def test_summary_preserves_unexecuted_states_and_tracks_digest(self):
        facts = base()
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "facts.json"
            path.write_text(json.dumps(facts), encoding="utf-8")
            result = workflow.summary(path, facts)
            self.assertEqual("not-run", result["delivery"]["runtime_checks"]["status"])
            before = result["facts_sha256"]
            facts["title"] = "Updated synthetic task"
            path.write_text(json.dumps(facts), encoding="utf-8")
            self.assertNotEqual(before, workflow.summary(path, facts)["facts_sha256"])

    def test_malformed_shape_is_rejected_without_summary_crash(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "invalid.json"
            path.write_text("[]", encoding="utf-8")
            self.assertTrue(workflow.summary(path, [])["errors"])

    def test_canonical_directory_must_match_task_and_template_stays_template(self):
        facts = base()
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "tasks" / "2026-02-30-bad" / "facts.json"
            path.parent.mkdir(parents=True)
            path.write_text(json.dumps(facts), encoding="utf-8")
            self.assertTrue(any("directory" in x for x in workflow.summary(path, facts)["errors"]))
            facts["extensions"]["is_template"] = True
            self.assertTrue(any("template" in x for x in workflow.summary(path, facts)["errors"]))

    def test_workspace_check_reports_invalid_config_without_falling_back(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "api" / ".git").mkdir(parents=True)
            (root / "CLAUDE.md").write_text("@AGENTS.md\n", encoding="utf-8")
            config = root / "workflow.workspace.json"
            config.write_text(json.dumps({"projects": ["api", "api", "missing", "../out", "*", ""]}), encoding="utf-8")
            result = workflow.workspace_check(root)
            text = "\n".join(result["issues"])
            for needle in ("duplicated", "missing: directory does not exist", "outside", "plain relative", "non-empty"):
                self.assertIn(needle, text)
            self.assertEqual(result["projects"][0], {"name": "api", "exists": True, "git": True, "agents_md": False})
            for data in ({"projects": [], "x": 1}, ["api"]):
                config.write_text(json.dumps(data), encoding="utf-8")
                result = workflow.workspace_check(root)
                self.assertFalse(result["ok"])
                self.assertEqual([], result["projects"])
            config.write_text("{", encoding="utf-8")
            result = workflow.workspace_check(root)
            self.assertFalse(result["ok"])
            self.assertEqual([], result["projects"])

    def test_projects_are_discovered_without_setup_or_claude_links(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for name in ("service-x", "mobile", "workflows", ".agents", ".tools", ".github", ".cache", "reports", "evidence", "_work", "node_modules"):
                (root / name).mkdir()
            (root / "CLAUDE.md").write_text("@AGENTS.md\n", encoding="utf-8")
            (root / ".agents/skills/demo").mkdir(parents=True)
            (root / ".agents/skills/demo/SKILL.md").write_text("demo", encoding="utf-8")
            result = workflow.workspace_check(root)
            self.assertTrue(result["ok"], result["issues"])
            self.assertFalse(result["config_present"])
            self.assertEqual(["mobile", "service-x"], [x["name"] for x in result["projects"]])
            self.assertEqual(["demo"], result["skills"])

    def test_optional_config_limits_discovery_including_empty_selection(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for name in ("api", "web"):
                (root / name).mkdir()
            (root / "CLAUDE.md").write_text("@AGENTS.md\n", encoding="utf-8")
            config = root / "workflow.workspace.json"
            for names in (["web"], []):
                config.write_text(json.dumps({"projects": names}), encoding="utf-8")
                result = workflow.workspace_check(root)
                self.assertTrue(result["ok"], result["issues"])
                self.assertEqual(names, [x["name"] for x in result["projects"]])

    def test_claude_compatibility_preserves_metadata_and_uses_authoritative_source(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "CLAUDE.md").write_text("@AGENTS.md\n", encoding="utf-8")
            source = root / ".agents/skills/demo/SKILL.md"
            entry = root / ".claude/skills/demo/SKILL.md"
            source.parent.mkdir(parents=True)
            entry.parent.mkdir(parents=True)
            header = "---\nname: demo\ndescription: Synthetic user-only skill\ndisable-model-invocation: true\n---\n"
            source.write_text(header + "Authoritative method\n", encoding="utf-8")
            route = "../../../.agents/skills/demo/SKILL.md"
            entry.write_text(header + route, encoding="utf-8")
            self.assertTrue(workflow.workspace_check(root)["ok"])
            entry.write_text((header + route).replace("invocation: true", "invocation: false"), encoding="utf-8")
            self.assertTrue(any("metadata differs" in x for x in workflow.workspace_check(root)["issues"]))

    def test_claude_missing_entries_and_wrong_routes_are_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "CLAUDE.md").write_text("@AGENTS.md\n", encoding="utf-8")
            source = root / ".agents/skills/demo/SKILL.md"
            entry = root / ".claude/skills/demo/SKILL.md"
            source.parent.mkdir(parents=True)
            entry.parent.mkdir(parents=True)
            header = "---\nname: demo\ndescription: Synthetic skill\n---\n"
            source.write_text(header + "Authoritative method\n", encoding="utf-8")
            self.assertTrue(any("entry is missing" in x for x in workflow.workspace_check(root)["issues"]))
            entry.write_text(header + "Read another skill", encoding="utf-8")
            self.assertTrue(any("route is missing" in x for x in workflow.workspace_check(root)["issues"]))


class DocToolTests(unittest.TestCase):
    def test_downloaded_workspace_discovers_cli_without_environment_or_current_directory(self):
        with tempfile.TemporaryDirectory(prefix="workflow with spaces ") as temp:
            root = Path(temp)
            cli = root / ".tools/doc-tool/DocTool/doc-tool-cli.exe"
            cli.parent.mkdir(parents=True)
            cli.write_bytes(b"synthetic executable; must not run")
            (root / "CLAUDE.md").write_text("@AGENTS.md\n", encoding="utf-8")
            with mock.patch.dict(workflow.os.environ, {}, clear=True):
                result = workflow.doctor(root)
            self.assertEqual(str(cli), result["doc_tool_cli"])
            self.assertEqual("bundled", result["doc_tool_cli_source"])
            self.assertTrue(result["cli_file_present"])
            self.assertFalse(result["runtime_verified"])
            self.assertEqual([], result["workspace"]["projects"])

    def test_explicit_custom_cli_remains_an_optional_override(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            cli = root / "custom-cli.exe"
            cli.write_bytes(b"synthetic")
            with mock.patch.dict(workflow.os.environ, {"DOC_TOOL_CLI": str(cli)}):
                result = workflow.doctor(root)
            self.assertEqual(str(cli), result["doc_tool_cli"])
            self.assertEqual("environment", result["doc_tool_cli_source"])
            self.assertTrue(result["cli_file_present"])

    def test_invalid_explicit_override_is_reported_instead_of_silent_fallback(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            bundled = root / ".tools/doc-tool/DocTool/doc-tool-cli.exe"
            bundled.parent.mkdir(parents=True)
            bundled.write_bytes(b"synthetic")
            for configured in ("relative-cli.exe", str(root / "missing.exe")):
                with self.subTest(configured=configured), mock.patch.dict(workflow.os.environ, {"DOC_TOOL_CLI": configured}):
                    result = workflow.doctor(root)
                self.assertEqual(configured, result["doc_tool_cli"])
                self.assertEqual("environment", result["doc_tool_cli_source"])
                self.assertFalse(result["cli_file_present"])

    def test_incomplete_download_reports_the_expected_bundled_path(self):
        with tempfile.TemporaryDirectory() as temp, mock.patch.dict(workflow.os.environ, {}, clear=True):
            root = Path(temp)
            result = workflow.doctor(root)
            self.assertEqual(str(root / ".tools/doc-tool/DocTool/doc-tool-cli.exe"), result["doc_tool_cli"])
            self.assertFalse(result["cli_file_present"])
            self.assertFalse(result["runtime_verified"])


if __name__ == "__main__":
    unittest.main()
