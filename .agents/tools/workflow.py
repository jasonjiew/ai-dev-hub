"""Read-only workflow facts validation, summaries and environment discovery.

Python standard library only. Never executes commands from facts, launches
document tools, changes repository files or installs dependencies.
"""

import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import sys
from datetime import date, datetime


ROOT = Path(__file__).resolve().parents[2]
SCHEMA = ROOT / "workflows/schemas/task-facts.schema.json"
STAGE_KINDS = {"static_checks": "static", "runtime_checks": "runtime",
               "document_checks": "document", "deployment": "deployment",
               "customer_recovery": "customer-recovery"}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_json(path):
    def unique_object(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("Duplicate JSON key: " + key)
            result[key] = value
        return result
    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_object)


def shape_errors(value, schema, definitions, location="$", errors=None):
    """Validate the assertion keywords used by our versioned local schema.

    This is deliberately not a general JSON Schema engine. Unknown keywords
    fail closed so future schema changes cannot silently lose constraints.
    """
    if errors is None:
        errors = []
    supported = {"$schema", "$defs", "title", "$ref", "type", "enum", "required",
                 "properties", "additionalProperties", "items", "uniqueItems",
                 "pattern", "format", "minLength", "minimum"}
    unknown = set(schema) - supported
    if unknown:
        raise ValueError("Unsupported schema keywords: " + ", ".join(sorted(unknown)))
    if "$ref" in schema:
        ref = schema["$ref"]
        if not ref.startswith("#/$defs/"):
            raise ValueError("Only local definitions are supported")
        return shape_errors(value, definitions[ref.split("/")[-1]], definitions, location, errors)
    types = {"object": lambda x: isinstance(x, dict), "array": lambda x: isinstance(x, list),
             "string": lambda x: isinstance(x, str), "integer": lambda x: type(x) is int,
             "boolean": lambda x: type(x) is bool, "null": lambda x: x is None}
    expected = schema.get("type")
    if expected:
        expected = expected if isinstance(expected, list) else [expected]
        if not any(types[t](value) for t in expected):
            errors.append(f"{location}: expected {expected}")
            return errors
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{location}: invalid enum value {value!r}")
    if isinstance(value, dict):
        for key in schema.get("required", []):
            if key not in value:
                errors.append(f"{location}.{key}: required")
        props = schema.get("properties", {})
        if schema.get("additionalProperties") is False:
            for key in value.keys() - props.keys():
                errors.append(f"{location}.{key}: unknown field; use extensions for scenario data")
        for key in value.keys() & props.keys():
            shape_errors(value[key], props[key], definitions, f"{location}.{key}", errors)
    if isinstance(value, list):
        if schema.get("uniqueItems") and len({json.dumps(x, sort_keys=True) for x in value}) != len(value):
            errors.append(f"{location}: duplicate items")
        for i, item in enumerate(value):
            if "items" in schema:
                shape_errors(item, schema["items"], definitions, f"{location}[{i}]", errors)
    if isinstance(value, str):
        if len(value) < schema.get("minLength", 0):
            errors.append(f"{location}: empty string")
        if "pattern" in schema and not re.search(schema["pattern"], value):
            errors.append(f"{location}: invalid format")
        if schema.get("format") == "date":
            try:
                if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
                    raise ValueError(value)
                date.fromisoformat(value)
            except ValueError:
                errors.append(f"{location}: invalid calendar date")
    if type(value) is int and value < schema.get("minimum", value):
        errors.append(f"{location}: below minimum")
    return errors


def validate_facts(facts):
    schema = load_json(SCHEMA)
    errors = shape_errors(facts, schema, schema["$defs"])
    if errors:
        return errors
    if not facts["task_id"].startswith(facts["date"] + "-"):
        errors.append("task_id: must start with the actual task date")
    exclusions_file = ROOT / "evidence/legacy-exclusions.json"
    exclusions = load_json(exclusions_file)["exclusions"] if exclusions_file.is_file() else []
    excluded_paths = [x["path"].replace("\\", "/").lower() for x in exclusions]
    for source in facts["sources"]:
        locator = source["locator"].replace("\\", "/").lower()
        if any(path in locator for path in excluded_paths):
            errors.append(f"source {source['id']}: excluded legacy placeholder cannot be execution evidence")
    for collection in ("sources", "claims", "checks", "todos"):
        ids = [x["id"] for x in facts[collection]]
        if len(ids) != len(set(ids)):
            errors.append(f"{collection}: duplicate IDs")
    sources = {x["id"]: x for x in facts["sources"]}
    checks = {x["id"]: x for x in facts["checks"]}

    def references(item, where):
        for sid in item.get("source_ids", []):
            if sid not in sources:
                errors.append(f"{where}: unknown source {sid}")

    for group in ("claims", "checks", "todos", "artifacts"):
        for item in facts[group]:
            references(item, group + ":" + item.get("id", item.get("path", "")))
    for claim in facts["claims"]:
        if claim["kind"] != "hypothesis" and not claim["source_ids"]:
            errors.append(f"claim {claim['id']}: confirmed statements require sources")
    for check in checks.values():
        state = check["status"]
        counts = check.get("case_counts")
        if counts is not None:
            executed = counts["total"] - counts["skipped"]
            if executed < counts["failures"] + counts["errors"] or executed != check["executed_cases"]:
                errors.append(f"check {check['id']}: inconsistent case counts")
            if state == "passed" and (counts["failures"] or counts["errors"]):
                errors.append(f"check {check['id']}: test failures/errors cannot be passed")
        if state in ("passed", "failed"):
            if not all(check[k] for k in ("version", "environment", "method", "source_ids")):
                errors.append(f"check {check['id']}: executed result needs version/environment/method/sources")
        if state == "passed":
            if check["exit_code"] not in (0, None):
                errors.append(f"check {check['id']}: passed with nonzero exit code")
            if check["kind"] == "runtime" and not check["executed_cases"]:
                errors.append(f"check {check['id']}: runtime passed with zero/unknown executed cases")
        if state in ("not-run", "blocked", "not-applicable") and not check["reason"]:
            errors.append(f"check {check['id']}: state needs a reason")
        if state in ("not-run", "blocked", "not-applicable") and check["executed_cases"] not in (0, None):
            errors.append(f"check {check['id']}: unexecuted state has executed cases")
        if state == "not-run" and check["exit_code"] is not None:
            errors.append(f"check {check['id']}: not-run has an exit code")
    impl = facts["delivery"]["implementation"]
    references(impl, "implementation")
    if impl["status"] in ("done", "partial") and not impl["source_ids"]:
        errors.append("implementation: done/partial needs evidence")
    if impl["status"] not in ("done", "partial") and not impl["reason"]:
        errors.append("implementation: state needs a reason")
    for stage_name, kind in STAGE_KINDS.items():
        if stage_name not in facts["delivery"]:
            continue
        stage = facts["delivery"][stage_name]
        linked = []
        for cid in stage["check_ids"]:
            if cid not in checks:
                errors.append(f"{stage_name}: unknown check {cid}")
            elif checks[cid]["kind"] != kind:
                errors.append(f"{stage_name}: wrong check kind {cid}")
            else:
                linked.append(checks[cid])
        expected_ids = {x["id"] for x in checks.values() if x["kind"] == kind}
        if set(stage["check_ids"]) != expected_ids:
            errors.append(f"{stage_name}: include all recorded checks of this kind, not a selected subset")
        if stage["status"] in ("passed", "failed") and not linked:
            errors.append(f"{stage_name}: executed stage requires matching checks")
        if stage["status"] == "passed" and any(x["status"] != "passed" for x in linked):
            errors.append(f"{stage_name}: cannot promote failed/unexecuted checks")
        if stage["status"] == "failed" and not any(x["status"] == "failed" for x in linked):
            errors.append(f"{stage_name}: failed without a failed check")
        if stage["status"] in ("not-run", "blocked", "not-applicable") and not stage["reason"]:
            errors.append(f"{stage_name}: state needs a reason")
        if stage["status"] in ("not-run", "not-applicable") and any(x["status"] != stage["status"] for x in linked):
            errors.append(f"{stage_name}: unexecuted stage contradicts recorded checks")
    if any(x["kind"] == "document" for x in checks.values()) and "document_checks" not in facts["delivery"]:
        errors.append("document_checks: required when document checks are recorded")
    mode = facts["routing"]["report_mode"]
    incident = facts.get("incident")
    if mode != "none" and (not incident or incident["actual_impact"] != "confirmed"):
        errors.append("report: actual impact must be confirmed; otherwise use a general investigation")
    if incident:
        references({"source_ids": incident["impact_source_ids"]}, "incident impact")
        if incident["actual_impact"] == "confirmed" and not incident["impact_source_ids"]:
            errors.append("incident: confirmed impact needs sources")
        for key in ("nacc", "report_scope"):
            references(incident[key], key)
            if incident[key]["status"] == "confirmed" and not incident[key]["source_ids"]:
                errors.append(f"{key}: confirmed needs sources")
        for event in incident["timeline"]:
            references(event, "timeline")
            if event["value"] is not None and not event["source_ids"]:
                errors.append("timeline: known time needs a source; preserve its precision")
            if event["value"] is not None:
                try:
                    value = event["value"]
                    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}(?:T\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:Z|[+-]\d{2}:\d{2}))?", value):
                        raise ValueError(value)
                    datetime.fromisoformat(value.replace("Z", "+00:00"))
                except ValueError:
                    errors.append("timeline: use a real ISO date or timestamp with timezone; do not invent precision")
                if event["event"] not in ("git-commit", "merge") and event["source_ids"] and all(
                        sources.get(sid, {}).get("type") == "git" for sid in event["source_ids"]):
                    errors.append("timeline: Git metadata cannot alone prove a site incident/recovery time")
        if "site" in incident:
            references(incident["site"], "site")
        for approval in incident["approvals"]:
            references(approval, "approval")
        roles = [x["role"] for x in incident["approvals"]]
        if len(roles) != len(set(roles)):
            errors.append("approvals: duplicate roles")
        if mode == "draft" and incident["nacc"]["status"] == "not-nacc":
            errors.append("report: known non-NACC uses a general technical retrospective")
        if mode == "final":
            site = incident.get("site")
            if not site or not all(site[k] for k in ("version", "environment", "source_ids")):
                errors.append("final: actual site version/environment and sources required")
            elif all(sources.get(sid, {}).get("type") == "git" for sid in site["source_ids"]):
                errors.append("final: Git alone cannot prove the deployed site version")
            if not any(x["value"] is not None and x["source_ids"] and x["event"] not in ("git-commit", "merge")
                       for x in incident["timeline"]):
                errors.append("final: at least one sourced actual site timeline event required")
            if incident["nacc"]["status"] != "confirmed" or not incident["nacc"]["authority"]:
                errors.append("final: NACC decision and authority required")
            if incident["report_scope"]["status"] != "confirmed" or not incident["report_scope"]["text"]:
                errors.append("final: confirmed report scope required")
            if not all(incident["metadata"].values()):
                errors.append("final: complete report metadata required")
            approvals = {x["role"]: x for x in incident["approvals"]}
            for role in ("author", "reviewer", "approver"):
                if role not in approvals or not approvals[role]["source_ids"]:
                    errors.append(f"final: {role} approval evidence required")
                elif approvals[role]["person"] != incident["metadata"][role]:
                    errors.append(f"final: {role} metadata/approval mismatch")
            if any(x["blocks_final"] and x["status"] != "closed" for x in facts["todos"]):
                errors.append("final: blocking TODOs remain")
            unfinished = [name for name in ("static_checks", "runtime_checks", "deployment", "customer_recovery")
                          if facts["delivery"][name]["status"] not in ("passed", "not-applicable")]
            if unfinished:
                accepted = incident.get("remaining_work_approval")
                if not accepted or not accepted["source_ids"] or not accepted["follow_up"]:
                    errors.append("final: unfinished validation/recovery needs approved follow-up evidence")
                else:
                    references(accepted, "remaining work approval")
                    if not any(sources.get(x, {}).get("type") == "approval" for x in accepted["source_ids"]):
                        errors.append("final: remaining work requires an approval source")
                    todos = {x["id"]: x for x in facts["todos"]}
                    covered = {x["stage"] for x in accepted["follow_up"]}
                    if not set(unfinished).issubset(covered):
                        errors.append("final: approved follow-up must cover every unfinished stage")
                    for item in accepted["follow_up"]:
                        todo = todos.get(item["todo_id"])
                        if not todo or todo["status"] != "open" or not todo["owner"] or not todo["due"]:
                            errors.append("final: approved follow-up needs an open TODO, owner and deadline")
    for todo in facts["todos"]:
        if todo["status"] == "closed" and not todo["source_ids"]:
            errors.append(f"todo {todo['id']}: closed without evidence")
    return errors


def summary(path, facts):
    errors = validate_facts(facts)
    if not isinstance(facts, dict):
        facts = {}
    if path.parent.parent.name in ("tasks", "fault-reports") and path.parent.name != facts.get("task_id"):
        errors.append("facts directory: canonical task directory must match task_id")
    extensions = facts.get("extensions", {})
    if isinstance(extensions, dict) and extensions.get("is_template") and "templates" not in path.parts:
        errors.append("template: cannot be promoted to a real task without replacing example facts")
    return {"schema_version": "1.0", "facts_path": str(path.resolve()),
            "facts_sha256": digest(path), "task_id": facts.get("task_id"),
            "facts_consistency": "failed" if errors else "passed", "errors": errors,
            "routing": facts.get("routing"), "delivery": facts.get("delivery"),
            "artifacts": facts.get("artifacts"),
            "open_todos": [x for x in facts.get("todos", []) if isinstance(x, dict) and x.get("status") != "closed"]
                          if isinstance(facts.get("todos", []), list) else [],
            "meaning": "Consistency only; no commands executed, no approval or recovery implied."}


def snapshot(root, rules):
    paths = ["POLICY.md", "AGENTS.md", "WORKFLOW.md"] + rules
    records = []
    for name in dict.fromkeys(paths):
        path = Path(name)
        path = path if path.is_absolute() else root / path
        records.append({"path": name, "sha256": digest(path) if path.is_file() else None})
    return {"root": str(root.resolve()), "rule_snapshot": records,
            "meaning": "File snapshot only; not proof that a rule was loaded or authorization."}


WORKSPACE_GLOB = re.compile(r"[*?\[\]$%~]")


def workspace_check(root=ROOT):
    """Discover immediate child projects; an optional config narrows the list."""
    root = Path(root).resolve()
    issues, projects = [], []
    config = root / "workflow.workspace.json"
    if config.is_file():
        try:
            data = load_json(config)
        except (OSError, ValueError) as exc:
            data = None
            issues.append(f"workflow.workspace.json: invalid JSON ({exc})")
        if data is not None:
            if not isinstance(data, dict) or set(data) != {"projects"} or not isinstance(data["projects"], list):
                issues.append('workflow.workspace.json: must be {"projects": [...]} with no other fields')
            else:
                seen = set()
                for item in data["projects"]:
                    if not isinstance(item, str) or not item.strip():
                        issues.append(f"project {item!r}: must be a non-empty string")
                        continue
                    if item in seen:
                        issues.append(f"project {item}: duplicated")
                        continue
                    seen.add(item)
                    if Path(item).is_absolute() or re.match(r"^[A-Za-z]:", item) or WORKSPACE_GLOB.search(item):
                        issues.append(f"project {item}: must be a plain relative directory")
                        continue
                    path = (root / item).resolve()
                    if root.resolve() not in path.parents:
                        issues.append(f"project {item}: outside the workspace root")
                        continue
                    projects.append({"name": item, "exists": path.is_dir(),
                                     "git": (path / ".git").exists(),
                                     "agents_md": (path / "AGENTS.md").is_file()})
                    if not path.is_dir():
                        issues.append(f"project {item}: directory does not exist")
    else:
        reserved = {"workflows", "reports", "evidence", "_work", "node_modules", "__pycache__"}
        for child in sorted(root.iterdir()):
            if child.name.startswith(".") or child.name in reserved or not child.is_dir():
                continue
            resolved = child.resolve()
            if root not in resolved.parents:
                issues.append(f"project {child.name}: outside the workspace root")
                continue
            projects.append({"name": child.name, "exists": True,
                             "git": (child / ".git").exists(),
                             "agents_md": (child / "AGENTS.md").is_file()})
    claude = root / "CLAUDE.md"
    if not (claude.is_file() and "@AGENTS.md" in claude.read_text(encoding="utf-8")):
        issues.append("CLAUDE.md: missing or does not import @AGENTS.md")
    skills = sorted(p.name for p in (root / ".agents/skills").iterdir() if (p / "SKILL.md").is_file()) \
        if (root / ".agents/skills").is_dir() else []
    if (root / ".claude").exists():
        for name in skills:
            source = root / ".agents/skills" / name / "SKILL.md"
            alias = root / ".claude/skills" / name / "SKILL.md"
            if root not in alias.resolve().parents:
                issues.append(f"Claude skill {name}: entry resolves outside the workspace")
                continue
            if not alias.is_file():
                issues.append(f"Claude skill {name}: compatibility entry is missing")
                continue
            if alias.resolve() == source.resolve():
                continue
            original = source.read_text(encoding="utf-8")
            entry = alias.read_text(encoding="utf-8")
            if not original.startswith("---\n") or original.partition("\n---")[0] != entry.partition("\n---")[0]:
                issues.append(f"Claude skill {name}: metadata differs from the authoritative skill")
            route = f"../../../.agents/skills/{name}/SKILL.md"
            if route not in entry:
                issues.append(f"Claude skill {name}: authoritative route is missing")
    return {"config_present": config.is_file(), "projects": projects, "skills": skills,
            "issues": issues, "ok": not issues}


def doctor(root=None):
    root = Path(root if root is not None else ROOT).resolve()
    configured = os.environ.get("DOC_TOOL_CLI")
    cli = Path(configured) if configured else root / ".tools/doc-tool/DocTool/doc-tool-cli.exe"
    word = False
    if sys.platform == "win32":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, r"Word.Application\CLSID"):
                word = True
        except OSError:
            pass
    return {"python": sys.executable, "doc_tool_cli": str(cli),
            "doc_tool_cli_source": "environment" if configured else "bundled",
            "cli_file_present": cli.is_absolute() and cli.is_file(),
            "word_registered": word, "libreoffice_path": shutil.which("soffice"),
            "pdftoppm_path": shutil.which("pdftoppm"),
            "python_packages": {x: importlib.util.find_spec(x) is not None for x in ("yaml", "win32com", "docx")},
            "runtime_verified": False, "workspace": workspace_check(root),
            "meaning": "Static discovery only. No CLI/Word process, build, install or rendering executed."}


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for command in ("validate", "summary"):
        sub.add_parser(command).add_argument("facts", type=Path)
    snap = sub.add_parser("snapshot")
    snap.add_argument("--root", type=Path, required=True)
    snap.add_argument("--rule", action="append", default=[])
    sub.add_parser("doctor")
    args = parser.parse_args(argv)
    try:
        if args.command in ("validate", "summary"):
            facts = load_json(args.facts)
            result = summary(args.facts, facts)
            if args.command == "validate":
                result.pop("delivery", None)
                result.pop("open_todos", None)
            code = 1 if result["errors"] else 0
        elif args.command == "snapshot":
            if not args.root.is_dir():
                raise ValueError("Workspace root does not exist")
            result, code = snapshot(args.root, args.rule), 0
        else:
            result, code = doctor(), 0
    except (OSError, ValueError, KeyError, TypeError) as exc:
        result, code = {"error": str(exc)}, 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
