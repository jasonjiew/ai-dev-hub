"""Read explicit JUnit/TRX/Jest-Vitest JSON evidence; never execute tests or inspect project config.

This checks the supplied reports, not whether the claimed command really ran or
whether the reports cover the requested behavior. See workflows/test-truth.md.
"""

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET


MAX_REPORT_BYTES = 32 * 1024 * 1024
COUNT_KEYS = ("tests", "failures", "errors", "skipped")
FORMAT_VERSION = 2
PARSER_VERSION = "0.4.0"
# Output folders that normally sit directly under a module; the module is the path before them.
OUTPUT_DIRS = frozenset({"target", "build", "bin", "obj", "surefire-reports",
                         "failsafe-reports", "TestResults", "test-results"})
ROOT_MODULE = "."


class EvidenceError(ValueError):
    pass


def output_identity():
    """Version this tool's JSON independently of task-facts and test tools."""
    return {"kind": "test-truth", "format_version": FORMAT_VERSION,
            "parser_version": PARSER_VERSION}


def input_error(message):
    return {**output_identity(), "status": "blocked", "reason": message,
            "counts": None, "reports": [], "evidence_gaps": [message],
            "scope_complete": False}


def local_name(tag):
    return tag.rsplit("}", 1)[-1]


def integer(value):
    if not value or not value.isascii() or not value.isdecimal():
        raise EvidenceError("invalid report counter")
    try:
        return int(value)
    except ValueError as exc:
        raise EvidenceError("invalid report counter") from exc


def public_counts(counts):
    """Format 2 output: `total` replaces the internal `tests` key (XML attribute names stay private)."""
    return {"total": counts["tests"], "failures": counts["failures"],
            "errors": counts["errors"], "skipped": counts["skipped"]}


def public_entry(entry):
    return {**entry, "counts": public_counts(entry["counts"])}


def empty_counts():
    return dict.fromkeys(COUNT_KEYS, 0)


def normalize_module(value):
    text = value.replace("\\", "/").strip("/")
    if text in ("", "."):
        return ROOT_MODULE
    if any(part in ("", "..") for part in text.split("/")):
        raise EvidenceError("target module must be a plain relative folder")
    return text


def module_of(parts):
    """Module = folder before the first build-output folder; root when none exists.

    Different modules may legitimately contain a test with the same class and name,
    so identities are always compared together with their module.
    """
    for index, part in enumerate(parts[:-1]):
        if part in OUTPUT_DIRS:
            return "/".join(parts[:index]) or ROOT_MODULE
    return ROOT_MODULE


def junit_counts(root):
    """Return counts, whether the run failed, and (classname, name) per testcase."""
    if local_name(root.tag) not in ("testsuite", "testsuites"):
        raise EvidenceError("unsupported JUnit root")
    identities = []

    def visit(node):
        kind = local_name(node.tag)
        if kind == "testcase":
            states = {local_name(child.tag) for child in node}
            present = states & {"failure", "error", "skipped"}
            status = node.attrib.get("status", "run").lower()
            outcome = node.attrib.get("result", "completed").lower()
            if status not in ("run", "passed", "notrun", "disabled", "skipped"):
                raise EvidenceError("unsupported JUnit testcase status")
            if outcome not in ("completed", "passed", "suppressed", "skipped"):
                raise EvidenceError("unsupported JUnit testcase result")
            if status in ("notrun", "disabled", "skipped") or outcome in ("suppressed", "skipped"):
                present.add("skipped")
            if len(present) > 1:
                raise EvidenceError("testcase has contradictory outcomes")
            identities.append((node.attrib.get("classname", ""), node.attrib.get("name", "")))
            return {"tests": 1, "failures": int("failure" in present),
                    "errors": int("error" in present),
                    "skipped": int("skipped" in present)}
        result = empty_counts()
        for child in node:
            if local_name(child.tag) in ("testsuite", "testsuites", "testcase"):
                counts = visit(child)
                for key in COUNT_KEYS:
                    result[key] += counts[key]
            elif local_name(child.tag) in ("failure", "error", "skipped"):
                raise EvidenceError("suite-level outcomes need manual verification")
        if kind in ("testsuite", "testsuites"):
            for key in COUNT_KEYS:
                if key in node.attrib and integer(node.attrib[key]) != result[key]:
                    raise EvidenceError("JUnit summary disagrees with testcases")
            if "disabled" in node.attrib and integer(node.attrib["disabled"]) > result["skipped"]:
                raise EvidenceError("JUnit disabled cases are not accounted for")
        return result

    return visit(root), False, identities


def trx_counts(root):
    """Return counts, whether the run failed, and (testId, testName) per result."""
    if local_name(root.tag) != "TestRun":
        raise EvidenceError("unsupported TRX root")
    # Nested/data-driven result formats need their own contract; do not guess
    # which parent or child owns a count and accidentally certify a subset.
    if any(local_name(node.tag) == "InnerResults" for node in root.iter()):
        raise EvidenceError("nested TRX results require manual verification")
    counters = [node for node in root.iter() if local_name(node.tag) == "Counters"]
    summaries = [node for node in root.iter() if local_name(node.tag) == "ResultSummary"]
    if len(counters) != 1 or len(summaries) != 1:
        raise EvidenceError("TRX must contain one summary and counters block")
    result = empty_counts()
    identities = []
    for node in root.iter():
        if local_name(node.tag) != "UnitTestResult":
            continue
        outcome = node.attrib.get("outcome", "")
        result["tests"] += 1
        identities.append((node.attrib.get("testId", ""), node.attrib.get("testName", "")))
        if outcome == "Passed":
            continue
        if outcome == "Failed":
            result["failures"] += 1
        elif outcome in ("Error", "Timeout", "Aborted"):
            result["errors"] += 1
        elif outcome in ("NotExecuted", "Inconclusive", "NotRunnable", "Pending"):
            result["skipped"] += 1
        else:
            raise EvidenceError("unsupported TRX outcome")
    values = counters[0].attrib
    passed = result["tests"] - sum(result[key] for key in COUNT_KEYS[1:])
    for key, expected in (("total", result["tests"]), ("passed", passed),
                          ("failed", result["failures"])):
        if key not in values or integer(values[key]) != expected:
            raise EvidenceError("TRX counters disagree with results")
    if "executed" in values and not result["skipped"] and integer(values["executed"]) != result["tests"]:
        raise EvidenceError("TRX executed counter disagrees with results")
    summary_outcome = summaries[0].attrib.get("outcome", "")
    if summary_outcome not in ("Passed", "Completed", "Failed", "Error",
                               "Aborted", "Timeout", "Inconclusive", "NotExecuted"):
        raise EvidenceError("unsupported TRX summary outcome")
    failed_run = summary_outcome in ("Failed", "Error", "Aborted", "Timeout")
    # Setup/cleanup can fail even when every test result says Passed.
    failure_counters = ("error", "timeout", "aborted", "failed")
    failed_run = failed_run or any(integer(values[key]) > 0
                                   for key in failure_counters if key in values)
    failed_run = failed_run or any(local_name(node.tag) == "ErrorInfo"
                                   for node in summaries[0].iter())
    failed_run = failed_run or any(local_name(node.tag) == "RunInfo" and
                                   node.attrib.get("outcome") in ("Failed", "Error", "Aborted", "Timeout")
                                   for node in root.iter())
    if summary_outcome in ("Inconclusive", "NotExecuted") and not result["skipped"]:
        raise EvidenceError("TRX run is incomplete despite result counters")
    for key in ("notExecuted", "inconclusive", "notRunnable", "pending", "warning",
                "disconnected", "inProgress"):
        if key in values and integer(values[key]) > 0 and not result["skipped"]:
            raise EvidenceError("TRX contains incomplete results")
    return result, failed_run, identities




CONFIG_JSON_NAMES = frozenset({
    "package.json", "package-lock.json", "tsconfig.json", "jsconfig.json",
    "composer.json", "workflow.workspace.json", "facts.json", "task.json",
    "verification-receipt.json", "bundle.json", "upstream-manifest.json",
})


def jest_vitest_counts(payload):
    """Return counts, whether the run failed, and (suite, fullName) per assertion."""
    if not isinstance(payload, dict):
        raise EvidenceError("unsupported JSON test report root")
    required = ("numTotalTests", "numPassedTests", "numFailedTests", "testResults")
    if not all(k in payload for k in required) or not isinstance(payload["testResults"], list):
        raise EvidenceError("unsupported Jest/Vitest JSON report schema")
    if "success" in payload and not isinstance(payload["success"], bool):
        raise EvidenceError("invalid Jest/Vitest success flag")

    def nonneg_int(val):
        if isinstance(val, bool) or not isinstance(val, int) or val < 0:
            raise EvidenceError("invalid JSON report counter")
        return val

    declared_total = nonneg_int(payload["numTotalTests"])
    declared_passed = nonneg_int(payload["numPassedTests"])
    declared_failed = nonneg_int(payload["numFailedTests"])
    declared_pending = nonneg_int(payload.get("numPendingTests", 0))
    declared_todo = nonneg_int(payload.get("numTodoTests", 0))

    result = empty_counts()
    identities = []
    failed_run = payload.get("success") is False

    for suite in payload["testResults"]:
        if not isinstance(suite, dict):
            raise EvidenceError("invalid Jest/Vitest suite entry")
        suite_name = str(suite.get("name", ""))
        assertions = suite.get("assertionResults")
        if not isinstance(assertions, list):
            raise EvidenceError("Jest/Vitest suite missing assertionResults")
        if suite.get("status") == "failed" and not assertions:
            failed_run = True
        for item in assertions:
            if not isinstance(item, dict):
                raise EvidenceError("invalid Jest/Vitest assertion entry")
            status = str(item.get("status", "")).lower()
            full_name = str(item.get("fullName") or item.get("title") or "")
            identities.append((suite_name, full_name))
            result["tests"] += 1
            if status == "passed":
                continue
            if status == "failed":
                result["failures"] += 1
            elif status in ("pending", "skipped", "todo", "disabled"):
                result["skipped"] += 1
            else:
                raise EvidenceError("unsupported Jest/Vitest assertion status")

    observed_passed = result["tests"] - result["failures"] - result["errors"] - result["skipped"]
    if (
        declared_total != result["tests"]
        or declared_passed != observed_passed
        or declared_failed != result["failures"]
        or (declared_pending + declared_todo) != result["skipped"]
    ):
        raise EvidenceError("Jest/Vitest summary counters disagree with assertionResults")
    return result, failed_run, identities


def timestamp(value):
    try:
        result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise EvidenceError("timestamp must be ISO-8601 with timezone") from exc
    if result.tzinfo is None or result.utcoffset() is None:
        raise EvidenceError("timestamp needs an explicit timezone")
    return result.astimezone(timezone.utc)


def read_report(project, report, started_at, finished_at):
    candidate = Path(report)
    if not candidate.is_absolute():
        candidate = project / candidate
    path = candidate.resolve()
    try:
        relative = path.relative_to(project)
    except ValueError as exc:
        raise EvidenceError("report is outside the selected project") from exc
    suffix = path.suffix.lower()
    if suffix not in (".xml", ".trx", ".json"):
        raise EvidenceError("only explicit XML/TRX/JSON report files are accepted")
    if path.name.lower() in ("pom.xml", "settings.xml", "nuget.config") or path.name.lower() in CONFIG_JSON_NAMES:
        raise EvidenceError("configuration files are not test reports")
    if not path.is_file():
        raise EvidenceError("report is missing")
    before = path.stat()
    if before.st_size > MAX_REPORT_BYTES:
        raise EvidenceError("report exceeds the input size limit")
    modified = datetime.fromtimestamp(before.st_mtime, timezone.utc)
    # A two-second margin tolerates coarse filesystem timestamp resolution.
    if modified.timestamp() < started_at.timestamp() - 2:
        raise EvidenceError("report predates this run")
    if modified.timestamp() > finished_at.timestamp() + 2:
        raise EvidenceError("report was modified after this run")
    data = path.read_bytes()
    after = path.stat()
    if (before.st_mtime_ns, before.st_size) != (after.st_mtime_ns, after.st_size):
        raise EvidenceError("report changed while being read")
    if suffix == ".json":
        if b"\x00" in data:
            raise EvidenceError("NUL-encoded JSON report is unsupported")
        try:
            payload = json.loads(data.decode("utf-8-sig"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise EvidenceError("report JSON is malformed") from exc
        counts, failed_run, identities = jest_vitest_counts(payload)
    else:
        # UTF-16/32 files can hide ASCII declaration markers among NULs. Such
        # report encodings require manual conversion outside this read-only tool.
        if b"\x00" in data or b"<!doctype" in data.lower() or b"<!entity" in data.lower():
            raise EvidenceError("DTD/entity or NUL-encoded XML is unsupported")
        try:
            root = ET.fromstring(data)
        except ET.ParseError as exc:
            raise EvidenceError("report XML is malformed") from exc
        parser = trx_counts if local_name(root.tag) == "TestRun" else junit_counts
        counts, failed_run, identities = parser(root)
    if counts["tests"] < sum(counts[key] for key in COUNT_KEYS[1:]):
        raise EvidenceError("outcome counts exceed total tests")
    module = module_of(relative.parts)
    entry = {"path": relative.as_posix(), "module": module,
             "sha256": hashlib.sha256(data).hexdigest(),
             "modified_at": modified.isoformat(), "counts": counts,
             "run_failed": failed_run}
    return path, entry, [(module, classname, name) for classname, name in identities]


def evaluate(project, reports, command, environment, tool_version, started_at,
             finished_at, exit_code, target_modules=None):
    project = Path(project).resolve()
    if not project.is_dir():
        raise EvidenceError("selected project does not exist")
    if not all(value.strip() for value in (command, environment, tool_version)):
        raise EvidenceError("command, environment and tool version are required")
    started_at, finished_at = timestamp(started_at), timestamp(finished_at)
    if finished_at < started_at:
        raise EvidenceError("run ends before it starts")
    if finished_at.timestamp() > datetime.now(timezone.utc).timestamp() + 2:
        raise EvidenceError("run end is in the future")
    targets = None
    if target_modules:
        targets = {normalize_module(module) for module in target_modules}
    entries, problems, seen, digests, case_ids = [], [], set(), set(), set()
    for index, report in enumerate(reports, 1):
        try:
            path, entry, identities = read_report(project, report, started_at, finished_at)
            if path in seen or entry["sha256"] in digests:
                raise EvidenceError("duplicate report path or content")
            # Same module + same named case in two reports = aggregate copy, not extra evidence.
            # The same name in different modules is independent (checked by module key).
            named = {case for case in identities if case[2]}
            if named & case_ids:
                raise EvidenceError("same module testcase repeated across reports; aggregate copy")
            case_ids |= named
            seen.add(path)
            digests.add(entry["sha256"])
            entry["in_scope"] = targets is None or entry["module"] in targets
            entries.append(entry)
        except EvidenceError as exc:
            # EvidenceError messages are fixed strings, never report content.
            problems.append("report #{0}: {1}".format(index, str(exc)))
        except OSError:
            # OS exception details can contain untrusted paths; do not echo.
            problems.append("report #{0}: cannot read approved report".format(index))
    scoped = [entry for entry in entries if entry["in_scope"]]
    excluded = [entry for entry in entries if not entry["in_scope"]]
    if targets and reports:
        # A declared target module with no supplied report is a gap, never silent absence.
        covered = {entry["module"] for entry in scoped}
        for module in sorted(targets - covered):
            problems.append("declared target module has no supplied report: " + module)
    total = empty_counts()
    for entry in scoped:
        for key in COUNT_KEYS:
            total[key] += entry["counts"][key]
    # Without a declared scope every supplied report is in scope, so a zero-case
    # report beside executed cases is also treated as unexplained.
    if total["tests"] > 0 and any(entry["counts"]["tests"] == 0 for entry in scoped):
        problems.append("an in-scope report has no testcases; remove it or explain its scope")
    known_failure = bool(total["failures"] or total["errors"] or
                         any(entry["run_failed"] for entry in scoped))
    if not problems and total["tests"] == 0:
        status, reason = "not-run", "no executed testcases are evidenced in the scope"
    elif known_failure:
        status, reason = "failed", "current evidence contains failures/errors in the scope"
    elif problems:
        status, reason = "blocked", "report evidence needs correction; do not infer business failure"
    elif exit_code != 0:
        status, reason = "failed", "test command returned a nonzero exit code"
    elif total["skipped"]:
        status, reason = "not-run", "the supplied scope contains skipped/incomplete cases"
    else:
        status, reason = "passed", "supplied reports support this scope, subject to provenance review"
    return {**output_identity(), "status": status, "reason": reason, "counts": public_counts(total),
            "executed_cases": total["tests"] - total["skipped"],
            "command": command, "environment": environment, "tool_version": tool_version,
            "started_at": started_at.isoformat(), "finished_at": finished_at.isoformat(),
            "exit_code": exit_code, "reports": [public_entry(e) for e in entries], "evidence_gaps": problems,
            "scope": {"declared": targets is not None,
                      "target_modules": sorted(targets) if targets else [],
                      "excluded_reports": [{"path": entry["path"], "module": entry["module"],
                                            "counts": public_counts(entry["counts"]),
                                            "run_failed": entry["run_failed"]}
                                           for entry in excluded]},
            "command_failed": bool(exit_code != 0 or any(entry["run_failed"] for entry in scoped)),
            "scope_complete": False,
            "limitation": "Does not execute tests, prove command execution or establish expected coverage"}


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True)
    parser.add_argument("--report", action="append", default=[])
    parser.add_argument("--target-module", action="append", default=[],
                        help="module folder whose reports define the scope (repeatable)")
    parser.add_argument("--command", required=True)
    parser.add_argument("--environment", required=True)
    parser.add_argument("--tool-version", required=True)
    parser.add_argument("--started-at", required=True)
    parser.add_argument("--finished-at", required=True)
    parser.add_argument("--exit-code", type=int, required=True)
    args = parser.parse_args(argv)
    try:
        result = evaluate(args.project, args.report, args.command, args.environment,
                          args.tool_version, args.started_at, args.finished_at, args.exit_code,
                          args.target_module or None)
    except (EvidenceError, OSError) as exc:
        # Only explicit, non-sensitive input errors are returned; never XML text.
        message = str(exc) if isinstance(exc, EvidenceError) else "cannot access selected project"
        print(json.dumps(input_error(message), ensure_ascii=False))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["status"] == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())
