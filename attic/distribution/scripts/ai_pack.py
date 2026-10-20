"""Deterministic repository rule packs. Not an agent runner or a security sandbox.

Only the explicit maintainer writer applies a preflighted file plan. Configuration
selects resources; it cannot install tools, run commands, or authorize a task.
Python 3.10+ and the standard library; workflow.py remains read-only and unchanged.
"""

import copy
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import posixpath
import re
import stat
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
from workflow import load_json, shape_errors

ROOT = Path(__file__).resolve().parents[1]
CONFIG = "ai-workflow.json"
LOCK = "ai-workflow.lock.json"
WRITE_LOCK = ".ai-workflow-write.lock"
HASH_POLICY = "utf8-lf-v1"
TARGETS = {"generic", "codex", "claude"}
ENTRY_FILES = {"AGENTS.md", "CLAUDE.md", ".gitattributes", ".gitignore"}
MANDATORY_MANUAL = {"workflow-debug"}
TEXT_EXTENSIONS = {".md", ".txt", ".json", ".yaml", ".yml", ".py", ".ps1"}
CORE_FILES = (
    "AGENTS.md", "README.md", "WORKFLOW.md", "CHANGELOG.md",
    "workflows/change.md", "workflows/investigation.md", "workflows/document.md",
    "workflows/document-toolchain.md", "workflows/task-contract.md",
    "workflows/package-version.json", "workflows/schemas/task-facts.schema.json",
    "workflows/schemas/ai-workflow.schema.json", "workflows/schemas/ai-workflow.lock.schema.json",
    "scripts/workflow.py", "scripts/ai_pack.py", "scripts/export_ai_pack.py",
    "scripts/validate_ai_pack.py", "docs/usage.md", "docs/maintenance.md",
    "docs/architecture.md", "evidence/templates/task-facts.json",
    "evidence/templates/bug-investigation.md", "evidence/legacy-exclusions.json",
)
SOURCE_SCOPES = ("AGENTS.md", "README.md", "WORKFLOW.md", "CHANGELOG.md",
                 "workflows", "scripts", "docs", ".agents/skills", "evidence/templates",
                 "evidence/legacy-exclusions.json")
LINK = re.compile(r"(\[[^\]\n]*\]\()([^\s)]+)([^)\n]*\))")


class PackError(ValueError):
    pass


def text_bytes(data):
    """Canonical text hash/copy policy; CRLF and an optional UTF-8 BOM are portable."""
    return data.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n").encode("utf-8")


# Snapshot the producer code we loaded, rather than attributing another checkout's
# generator to this process. Alternate checkouts with identical producers work.
RUNNING_PRODUCER = {"scripts/" + name: text_bytes((Path(__file__).resolve().parent / name).read_bytes())
                    for name in ("ai_pack.py", "export_ai_pack.py", "workflow.py")}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def file_sha(data):
    return sha(text_bytes(data))


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")


def pretty(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def require_shape(value, schema, definitions=None):
    errors = shape_errors(value, schema, definitions or schema.get("$defs", {}))
    if errors:
        raise PackError("; ".join(errors))


def relative_name(name):
    if not isinstance(name, str) or not name or "\\" in name or ":" in name or "\x00" in name:
        raise PackError("Unsafe relative path: " + repr(name))
    path = PurePosixPath(name)
    if path.is_absolute() or str(path) != name or any(x in (".", "..") for x in path.parts):
        raise PackError("Unsafe relative path: " + name)
    for part in path.parts:
        # Apply the portable policy on every host, before any filesystem access.
        if (part.casefold() == ".git" or part.endswith((".", " "))
                or any(ord(c) < 32 or c in '<>"|?*' for c in part)):
            raise PackError("Non-portable path: " + name)
        stem = part.split(".", 1)[0].rstrip(" ")
        if re.fullmatch(r"(?i:con|prn|aux|nul|conin\$|conout\$|com[1-9¹²³]|lpt[1-9¹²³])", stem):
            raise PackError("Reserved Windows path: " + name)
    return path


def is_link(info):
    return stat.S_ISLNK(info.st_mode) or bool(getattr(info, "st_file_attributes", 0) & 0x400)


def root_path(value):
    path = Path(value).absolute()
    for component in (path, *path.parents):
        if is_link(component.lstat()):
            raise PackError("Repository/source root crosses a link or reparse point: " + str(component))
    path = path.resolve(strict=True)
    if not path.is_dir():
        raise PackError("Not a directory: " + str(path))
    return path


def safe_path(root, name, allow_leaf_link=False):
    path = root
    parts = relative_name(name).parts
    for index, part in enumerate(parts):
        path = path / part
        try:
            info = path.lstat()
        except FileNotFoundError:
            continue
        if is_link(info):
            if allow_leaf_link and index == len(parts) - 1 and stat.S_ISLNK(info.st_mode):
                return path  # Inspect the alias itself; never resolve or traverse it.
            raise PackError("Link/junction/reparse point is not allowed: " + name)
        if index < len(parts) - 1 and not stat.S_ISDIR(info.st_mode):
            raise PackError("Parent is not a directory: " + name)
    if not path.resolve().is_relative_to(root):
        raise PackError("Path escapes root: " + name)
    return path


def read_optional(root, name):
    path = safe_path(root, name)
    try:
        info = path.lstat()
    except FileNotFoundError:
        return None
    if not stat.S_ISREG(info.st_mode):
        raise PackError("Expected ordinary file: " + name)
    if info.st_nlink > 1:
        raise PackError("Hard-linked managed/source file is not allowed: " + name)
    return path.read_bytes()


def read_required(root, name):
    value = read_optional(root, name)
    if value is None:
        raise PackError("Required file missing: " + name)
    return value


def claude_alias(name):
    return bool(re.fullmatch(r"\.claude/skills/[a-z0-9][a-z0-9-]{0,63}", name))


def alias_target(name):
    if not claude_alias(name):
        raise PackError("Unsupported Skill alias: " + name)
    return "../../.ai-workflow/skills/" + name.rsplit("/", 1)[1]


def read_entry(root, name):
    if not claude_alias(name):
        return read_optional(root, name)
    path = safe_path(root, name, allow_leaf_link=True)
    try:
        info = path.lstat()
    except FileNotFoundError:
        return None
    if stat.S_ISLNK(info.st_mode):
        attributes = getattr(info, "st_file_attributes", None)
        if attributes is not None and not attributes & 0x10:
            raise PackError("Claude Skill alias must be a directory symlink: " + name)
        target = os.readlink(path)
        return target.replace("\\", "/") if os.name == "nt" else target
    if stat.S_ISDIR(info.st_mode):
        raise PackError("Claude Skill alias collides with a directory; preserve it and migrate explicitly: " + name)
    return read_optional(root, name)


def entry_bytes(value):
    return value.encode("utf-8") if isinstance(value, str) else value


def read_json(root, name):
    read_required(root, name)
    return load_json(safe_path(root, name))


def git_bytes(root, *args, input_data=None):
    env = os.environ.copy()
    env["GIT_OPTIONAL_LOCKS"] = "0"
    for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR"):
        env.pop(key, None)
    result = subprocess.run(["git", "-c", "core.fsmonitor=false", "-C", str(root), *args],
                            input=input_data, capture_output=True, env=env, check=False)
    if result.returncode:
        raise PackError("Read-only Git query failed: " + result.stderr.decode("utf-8", errors="replace").strip())
    return result.stdout


def git(root, *args):
    return git_bytes(root, *args).decode("utf-8", errors="strict").strip()


def committed_matches(root, ref, inputs):
    """Do not trust status alone: ignored, assume-unchanged and staged inputs exist."""
    tree = {}
    for row in git_bytes(root, "ls-tree", "-r", "-z", ref, "--", *SOURCE_SCOPES).split(b"\0"):
        if not row:
            continue
        meta, path = row.split(b"\t", 1)
        mode, kind, oid = meta.decode("ascii").split()
        name = path.decode("utf-8")
        if name in CORE_FILES or name.startswith(("workflows/profiles/", ".agents/skills/")):
            if kind != "blob" or mode not in {"100644", "100755"}:
                return False
            tree[name] = oid
    if set(tree) != set(inputs):
        return False
    names = sorted(tree)
    oids = [tree[name] for name in names]
    raw = git_bytes(root, "cat-file", "--batch", input_data=("\n".join(oids) + "\n").encode("ascii"))
    offset = 0
    for name, oid in zip(names, oids):
        end = raw.index(b"\n", offset)
        header = raw[offset:end].decode("ascii").split()
        if len(header) != 3 or header[:2] != [oid, "blob"]:
            raise PackError("Unexpected Git blob response")
        size = int(header[2]); offset = end + 1
        data = raw[offset:offset + size]; offset += size
        if len(data) != size or raw[offset:offset + 1] != b"\n":
            raise PackError("Truncated Git blob response")
        offset += 1
        if text_bytes(data) != inputs[name]:
            return False
    return offset == len(raw)


def repository_root(value):
    root = root_path(value)
    top = Path(git(root, "rev-parse", "--show-toplevel")).resolve()
    if top != root:
        raise PackError("--repo/--source-root must be the actual Git worktree root")
    return root


def source_identity(root, allow_dirty=False):
    repository_root(root)
    ref = git(root, "rev-parse", "HEAD")
    if not re.fullmatch(r"[0-9a-f]{40}", ref):
        raise PackError("A full SHA-1 source commit is required in v1")
    dirty = bool(git(root, "status", "--porcelain=v1", "--untracked-files=all", "--", *SOURCE_SCOPES))
    if dirty and not allow_dirty:
        raise PackError("Framework source has unreleased changes; review/commit first. --allow-dirty-source is for disposable rehearsals only")
    return ref, dirty


def config_schema(root):
    return read_json(root, "workflows/schemas/ai-workflow.schema.json")


def validate_config(value, schema):
    require_shape(value, schema)
    if not value["targets"]:
        raise PackError("targets must not be empty")
    if set(value["skills"]["enable"]) & set(value["skills"]["disable"]):
        raise PackError("A skill cannot be both enabled and disabled")
    return value


def markers(name):
    if name in (".gitattributes", ".gitignore"):
        return "# ai-workflow:begin", "# ai-workflow:end"
    return "<!-- ai-workflow:begin -->", "<!-- ai-workflow:end -->"


def block_span(data, name):
    if data is None:
        return None
    text = data.decode("utf-8")  # Preserve BOM and every byte outside the managed block.
    begin, end = markers(name)
    if begin not in text and end not in text:
        return None
    # Exclude the closing line's CR from the owned span; otherwise CRLF adds
    # a spurious canonical newline and changes an otherwise identical hash.
    pattern = re.compile(r"(?m)^" + re.escape(begin) + r"\r?$[\s\S]*?^" + re.escape(end) + r"(?=\r?$)")
    matches = list(pattern.finditer(text))
    if text.count(begin) != 1 or text.count(end) != 1 or len(matches) != 1:
        raise PackError("Ambiguous/incomplete managed block: " + name)
    match = matches[0]
    return text, match.start(), match.end()


def block_value(data, name):
    span = block_span(data, name)
    return None if span is None else text_bytes(span[0][span[1]:span[2]].encode("utf-8"))


def merge_block(data, name, body):
    begin, end = markers(name)
    span = block_span(data, name)
    text = "" if data is None else data.decode("utf-8")
    newline = "\r\n" if "\r\n" in text else "\n"
    value = (begin + "\n" + body.rstrip("\n") + "\n" + end).replace("\n", newline)
    if span is not None:
        return (text[:span[1]] + value + text[span[2]:]).encode("utf-8")
    separator = "" if not text else (newline if text.endswith(("\n", "\r")) else newline * 2)
    return (text + separator + value + newline).encode("utf-8")


def remove_block(data, name):
    span = block_span(data, name)
    if span is None:
        raise PackError("Owned block missing: " + name)
    return (span[0][:span[1]] + span[0][span[2]:]).encode("utf-8")


def owned_path(name, kind):
    relative_name(name)
    if kind == "block":
        return name in ENTRY_FILES
    if kind == "symlink":
        return claude_alias(name)
    if kind != "file":
        return False
    if name.startswith(".ai-workflow/"):
        return True
    return bool(re.fullmatch(r"\.(?:agents|claude)/skills/[a-z0-9][a-z0-9-]{0,63}/.+", name))


def unique_paths(records):
    result = {}
    folded = set()
    for item in records:
        name = item["path"]
        relative_name(name)
        if name.casefold() in folded:
            raise PackError("Duplicate/case-colliding manifest path: " + name)
        folded.add(name.casefold())
        result[name] = item
    return result


def load_lock(repo, schema_root, required=False):
    if read_optional(repo, LOCK) is None:
        if required:
            raise PackError("Lock missing; maintainer must generate and commit the package")
        return None
    lock = read_json(repo, LOCK)
    require_shape(lock, read_json(schema_root, "workflows/schemas/ai-workflow.lock.schema.json"))
    files = unique_paths(lock["files"])
    source_files = unique_paths(lock["framework"]["files"])
    if not files or not source_files or not lock["targets"]:
        raise PackError("Empty lock manifest is invalid")
    if lock["generator"]["version"] != lock["schemaVersion"]:
        raise PackError("Lock/generator format version mismatch")
    for name, item in files.items():
        if not owned_path(name, item["kind"]):
            raise PackError("Lock tries to own an unsupported path: " + name)
        if item["kind"] == "symlink":
            target = alias_target(name)
            canonical = ".ai-workflow/skills/" + name.rsplit("/", 1)[1] + "/SKILL.md"
            if (lock["schemaVersion"] != 2 or item["mode"] != "symlink" or item.get("target") != target
                    or item["sha256"] != sha(target.encode("utf-8")) or canonical not in files
                    or "claude" not in lock["targets"] or name.rsplit("/", 1)[1] not in lock["skills"]
                    or any(other.startswith(name + "/") for other in files)):
                raise PackError("Invalid/overlapping Claude Skill alias: " + name)
        elif item["mode"] != "regular" or "target" in item:
            raise PackError("Invalid ordinary resource mode/target: " + name)
        elif lock["schemaVersion"] == 2 and name.startswith(".claude/skills/"):
            raise PackError("v2 Claude Skills must be directory symlinks: " + name)
    if sha(json_bytes(lock["framework"]["files"])) != lock["framework"]["treeSha256"]:
        raise PackError("Source tree fingerprint mismatch")
    generator = source_files.get("scripts/ai_pack.py", {})
    if generator.get("sha256") != lock["generator"]["sha256"]:
        raise PackError("Generator fingerprint mismatch")
    profile = source_files.get("workflows/profiles/" + lock["profile"] + ".json", {})
    if profile.get("sha256") != lock["profileSha256"]:
        raise PackError("Profile fingerprint mismatch")
    return lock


def observed(data, name, kind):
    if data is None:
        return None
    if kind == "symlink":
        return sha(data.encode("utf-8")) if isinstance(data, str) else None
    if not isinstance(data, bytes):
        return None
    value = block_value(data, name) if kind == "block" else text_bytes(data)
    return None if value is None else sha(value)


def verify_owned(repo, lock):
    if lock is None:
        return
    for item in lock["files"]:
        data = read_entry(repo, item["path"])
        if data is None:
            raise PackError("Required file missing: " + item["path"])
        if observed(data, item["path"], item["kind"]) != item["sha256"]:
            raise PackError("Managed content changed; do not overwrite or re-lock it: " + item["path"])
        if item["kind"] == "symlink":
            safe_path(repo, ".ai-workflow/skills/" + item["path"].rsplit("/", 1)[1])
    verify_namespace(repo, lock)


def walk_files(root, directory):
    parent = safe_path(root, directory)
    if not parent.exists():
        return []
    result, pending, visited = [], [directory], 0
    while pending:
        current = safe_path(root, pending.pop())
        for path in sorted(current.iterdir(), key=lambda item: item.name):
            name = path.relative_to(root).as_posix()
            safe_path(root, name)  # Check before descending; never walk a junction then reject it.
            info = path.lstat(); visited += 1
            if is_link(info):
                raise PackError("Link/reparse point in managed tree: " + name)
            if stat.S_ISREG(info.st_mode):
                result.append(name)
            elif stat.S_ISDIR(info.st_mode):
                pending.append(name)
            else:
                raise PackError("Special file in managed tree: " + name)
            if visited > 2000 or len(result) > 1000:
                raise PackError("Managed/source tree exceeds v1 file budget")
    return sorted(result)


def verify_namespace(repo, lock):
    names = {x["path"] for x in lock["files"] if x["kind"] == "file"}
    directories = {".ai-workflow"}
    for name in names:
        if name.startswith((".agents/skills/", ".claude/skills/")):
            directories.add("/".join(name.split("/")[:3]))
    for directory in sorted(directories):
        for name in walk_files(repo, directory):
            if name not in names:
                raise PackError("Unowned file in managed namespace; preserve and resolve manually: " + name)


def catalog(source):
    files = {name: read_required(source, name) for name in CORE_FILES}
    for name in walk_files(source, "workflows/profiles"):
        if not name.endswith(".json"):
            raise PackError("Unexpected profile resource: " + name)
        files[name] = read_required(source, name)
    for name in walk_files(source, ".agents/skills"):
        path = relative_name(name)
        if len(path.parts) < 4 or not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", path.parts[2]):
            raise PackError("Invalid skill source path: " + name)
        if path.suffix.lower() not in TEXT_EXTENSIONS:
            raise PackError("Unsupported skill asset; review packaging/hash policy first: " + name)
        data = read_required(source, name)
        if len(data) > 1024 * 1024:
            raise PackError("Source resource exceeds v1 size budget: " + name)
        files[name] = data
    unique_paths([{"path": name} for name in files])
    return {name: text_bytes(data) for name, data in sorted(files.items())}


def resolve_selection(config, profile, available, schema):
    require_shape(profile, schema["$defs"]["profile"], schema["$defs"])
    if profile["name"] != config["profile"]:
        raise PackError("Profile name does not match its filename/config")
    selected = (set(profile["skills"]) | set(config["skills"]["enable"])) - set(config["skills"]["disable"])
    mentioned = set(profile["skills"]) | set().union(*[set(x) for x in config["skills"].values()])
    if mentioned - available:
        raise PackError("Unknown skill(s): " + ", ".join(sorted(mentioned - available)))
    if set(config["skills"]["manualOnly"]) - selected:
        raise PackError("manualOnly contains disabled/unselected skills")
    return sorted(selected)


def header_scalar(value, name):
    """The supported YAML subset: quoted strings or unambiguous plain strings.

    Do not pass unchecked YAML through to a native client. Flow collections,
    tags/anchors, multiline scalars and implicit scalar types require an explicit
    format extension; they are not interpreted by this standard-library parser.
    """
    value = value.strip()
    message = "Unsupported/invalid Skill frontmatter scalar: " + name
    if not value or re.search(r"[\x00-\x1f\x7f-\x9f\ufffe\uffff]", value):
        raise PackError(message)
    if value.startswith('"'):
        try:
            parsed = json.loads(value)
        except json.JSONDecodeError as exc:
            raise PackError(message) from exc
        if not isinstance(parsed, str):
            raise PackError(message)
        return parsed
    if value.startswith("'"):
        if not re.fullmatch(r"'(?:[^']|'')*'", value):
            raise PackError(message)
        return value[1:-1].replace("''", "'")
    if (value[0] in '[]{}&*!|>\"%@`#' or value.startswith(("- ", "? ", ": "))
            or re.search(r":(?:\s|$)|\s#|[\x00-\x1f]", value)
            or re.fullmatch(r"(?i:true|false|yes|no|on|off|null|~|[-+]?[0-9].*)", value)):
        raise PackError(message)
    return value


def yaml_string(value):
    encoded = json.dumps(value, ensure_ascii=False)
    return "".join("\\u%04x" % ord(char) if 0x7f <= ord(char) <= 0x9f or char in "\u2028\u2029\ufffe\uffff" else char for char in encoded)


def render_header(fields):
    lines = []
    for key, value in fields.items():
        if isinstance(value, dict):
            lines.append(key + (":" if value else ": {}"))
            lines += ["  " + child + ": " + yaml_string(item) for child, item in value.items()]
        elif key in {"disable-model-invocation", "user-invocable"}:
            lines.append(key + ": " + value)
        else:
            lines.append(key + ": " + yaml_string(value))
    return "\n".join(lines)


def skill_header(data, name):
    text = text_bytes(data).decode("utf-8")
    if not text.startswith("---\n") or "\n---\n" not in text[4:]:
        raise PackError("Skill needs YAML frontmatter: " + name)
    front, body = text[4:].split("\n---\n", 1)
    fields = {}
    allowed = {"name", "description", "license", "compatibility", "metadata", "disable-model-invocation", "user-invocable", "argument-hint"}
    section = None
    for line in front.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line.startswith(" "):
            match = re.fullmatch(r"  ([A-Za-z][A-Za-z0-9_-]*): *(.*)", line)
            if not match or section != "metadata":
                raise PackError("Unsupported frontmatter syntax: " + name)
            key, value = match.groups()
            if key in fields[section]:
                raise PackError("Duplicate frontmatter metadata key: " + name)
            fields[section][key] = header_scalar(value, name)
            continue
        match = re.fullmatch(r"([A-Za-z][A-Za-z0-9_-]*): *(.*)", line)
        if not match:
            raise PackError("Unsupported frontmatter syntax: " + name)
        key, value = match.groups()
        if key not in allowed or key in fields:
            raise PackError("Unsupported/duplicate native Skill field: " + key + " in " + name)
        section = None
        if key == "metadata":
            if value not in ("", "{}"):
                raise PackError("Unsupported frontmatter metadata mapping: " + name)
            fields[key] = {}
            section = key if not value else None
        elif key in {"disable-model-invocation", "user-invocable"}:
            if value not in ("true", "false"):
                raise PackError("Native frontmatter invocation flag must be a literal boolean: " + name)
            fields[key] = value
        else:
            fields[key] = header_scalar(value, name)
    if fields.get("name") != name or not fields.get("description"):
        raise PackError("Skill identity/description mismatch: " + name)
    return render_header(fields), body, fields


def openai_ui(data, name):
    """Accept only the small UI/policy subset we own; no dependencies/tools/hooks."""
    if data is None:
        return {}, False
    section = None
    result, seen, native_manual = {}, set(), False
    for line in text_bytes(data).decode("utf-8").splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line in ("interface:", "policy:"):
            if line in seen:
                raise PackError("Duplicate native YAML section: " + name)
            seen.add(line); section = line[:-1]
            continue
        match = re.fullmatch(r"  ([a-z_]+): (.+)", line)
        if not match or section is None:
            raise PackError("Unsupported native YAML syntax/capability: " + name)
        key, value = match.groups()
        token = section + "." + key
        if token in seen:
            raise PackError("Duplicate native YAML key: " + name)
        seen.add(token)
        if section == "interface" and key in {"display_name", "short_description", "default_prompt"}:
            try:
                parsed = json.loads(value)
            except json.JSONDecodeError as exc:
                raise PackError("Native UI values must be JSON-quoted strings: " + name) from exc
            if not isinstance(parsed, str):
                raise PackError("Native UI values must be strings: " + name)
            result[key] = parsed
        elif section == "policy" and key == "allow_implicit_invocation" and value in ("true", "false"):
            native_manual = value == "false"
        else:
            raise PackError("Unsupported native YAML field/capability: " + token)
    return result, native_manual


def render_openai(ui, name, manual):
    ui = ui or {"display_name": name, "short_description": "按本仓规则和当前任务范围使用此能力"}
    lines = ["interface:"] + ["  " + key + ": " + yaml_string(value) for key, value in ui.items()]
    lines += ["policy:", "  allow_implicit_invocation: " + ("false" if manual else "true")]
    return ("\n".join(lines) + "\n").encode("utf-8")


def core_destination(name):
    if name == "AGENTS.md":
        return ".ai-workflow/ENTRY.md"
    return ".ai-workflow/" + name


def rewrite_links(data, source_name, destination, selected):
    def replace(match):
        raw = match.group(2)
        if raw.startswith(("#", "/")) or re.match(r"[a-zA-Z][a-zA-Z0-9+.-]*:", raw):
            return match.group(0)
        path, sep, anchor = raw.partition("#")
        resolved = posixpath.normpath(posixpath.join(posixpath.dirname(source_name), path))
        own = "/".join(destination.split("/")[:3])
        if resolved in CORE_FILES or resolved in {"workflows", "workflows/profiles", "workflows/schemas", "scripts", "docs", "evidence/templates"} or resolved.startswith("workflows/profiles/"):
            target = core_destination(resolved)
        elif resolved.startswith(".agents/skills"):
            parts = resolved.split("/")
            if len(parts) >= 3 and parts[2] not in selected:
                raise PackError("Link points to an unselected Skill: " + source_name + " -> " + raw)
            # Inside a Skill view retain that view for references, licenses and scripts.
            source_own = "/".join(source_name.split("/")[:3])
            if source_name.startswith(".agents/skills/") and (resolved == source_own or resolved.startswith(source_own + "/")):
                target = own + resolved[len(source_own):] if not destination.startswith(".ai-workflow/skills/") else ".ai-workflow/skills/" + "/".join(parts[2:])
            else:
                target = ".ai-workflow/skills" + resolved[len(".agents/skills"):]
        elif resolved.startswith("docs/"):
            target = core_destination(resolved)
        else:
            raise PackError("Unpackaged relative link; make the dependency explicit: " + source_name + " -> " + raw)
        href = posixpath.relpath(target, posixpath.dirname(destination))
        if source_name.startswith(".agents/skills/") and not target.startswith(own + "/"):
            # Both lexical and filesystem resolution must work through a Claude
            # directory alias. Reach the repository root before changing views.
            href = "../" * len(PurePosixPath(destination).parent.parts) + target
        href += sep + anchor if sep else ""
        return match.group(1) + href + match.group(3)
    return LINK.sub(replace, data.decode("utf-8")).encode("utf-8")


def validate_links(files):
    """All relative Markdown dependencies must exist inside the generated pack."""
    for name, data in files.items():
        if not name.endswith(".md"):
            continue
        for match in LINK.finditer(data.decode("utf-8")):
            href = match.group(2)
            if href.startswith(("#", "/")) or re.match(r"[a-zA-Z][a-zA-Z0-9+.-]*:", href):
                continue
            path = href.partition("#")[0]
            target = posixpath.normpath(posixpath.join(posixpath.dirname(name), path))
            if target.startswith("../") or (target not in files and not any(x.startswith(target.rstrip("/") + "/") for x in files)):
                raise PackError("Broken/outside generated Markdown link: " + name + " -> " + href)


def check_legacy_entry(data, name):
    if data is None or name not in ("AGENTS.md", "CLAUDE.md"):
        return
    text = data.decode("utf-8-sig")
    if re.search(r"(?:\.\./|\.\.\\)(?:WORKFLOW\.md|AGENTS\.md|evidence[/\\]templates)", text, re.I):
        raise PackError("Human entry still depends on a parent framework; review/rebase it explicitly before onboarding: " + name)


def entry_body(config, profile, selected, manual):
    lines = ["## 仓内 AI 工作流（生成入口，人工规范仍适用）", "",
             "仓库标识：`" + config["repository"]["id"] + "`；profile：`" + config["profile"] + "`。",
             "从当前 Git 工作树根目录启动。先读 [.ai-workflow/ENTRY.md](.ai-workflow/ENTRY.md) 和",
             "[公共流程](.ai-workflow/WORKFLOW.md)，再按目标读取本文件已有人工规则、目录规则及必要 Skill。",
             "仅使用本仓包，不向父目录、其他业务仓或个人全局目录回退补齐规则/Skills。",
             "配置与 lock 仅选择和追溯资源，不增加当前任务授权，不证明宿主已强制隔离。", "",
             "跨仓接口关系保留；默认止于本仓接口契约。读取外部实现、执行外部命令或跨仓写入须有本次明确范围及宿主许可。",
             "仓内正常相对调用可追踪；不得按出现 `..` 就一刀切。索引、终端、缓存与任务证据按实际仓库+工作树隔离，旧任务授权不继承。", "",
             "技术栈提示：" + profile["description"] + "。版本和检查命令以本项目清单/锁文件为准，不自动升级依赖。", "",
             "### 本仓分发的能力", ""]
    for name in selected:
        suffix = "（仅用户每次显式要求；不自动附加）" if name in manual else "（按实际任务需要加载）"
        lines.append("- [" + name + "](.ai-workflow/skills/" + name + "/SKILL.md)" + suffix)
    if profile["reviewReferences"] and "workspace-change-review" in selected:
        lines += ["", "本 profile 的优先审查参考："]
        for reference in profile["reviewReferences"]:
            lines.append("- [" + reference + "](.ai-workflow/skills/workspace-change-review/" + reference + ")；先核对实际栈。")
    lines += ["", "未分发的能力不自动安装或借用全局同名项。`workflow-debug` 读取/维护不等于执行，普通交付不自动复盘。",
              "generic 入口不提供原生 Skill 禁调保证；Codex/Claude 的原生标记与所有宿主行为仍须按实际客户端验收。"]
    return "\n".join(lines) + "\n"


def attributes_body(selected, targets):
    lines = ["/.ai-workflow/** text eol=lf", "/ai-workflow.json text eol=lf", "/ai-workflow.lock.json text eol=lf"]
    if "codex" in targets:
        lines += ["/.agents/skills/" + name + "/** text eol=lf" for name in selected]
    if "claude" in targets:
        lines += ["/.claude/skills/" + name + " -text" for name in selected]
    return "\n".join(lines) + "\n"


def build_artifacts(source, config, allow_dirty=False):
    source = root_path(source)
    schema = config_schema(source)
    validate_config(config, schema)
    ref, dirty = source_identity(source, allow_dirty)
    if config["framework"]["ref"] != ref:
        raise PackError("Pinned framework.ref differs from source HEAD; choose the pinned checkout or explicitly --update-ref")
    inputs = catalog(source)
    for name, data in RUNNING_PRODUCER.items():
        if inputs.get(name) != data:
            raise PackError("Source differs from the executing generator: " + name +
                            "; run export_ai_pack.py from the selected source checkout")
    if not committed_matches(source, ref, inputs):
        if not allow_dirty:
            raise PackError("Source inputs do not match pinned commit (including ignored/staged/assume-unchanged content)")
        dirty = True
    profile_name = "workflows/profiles/" + config["profile"] + ".json"
    profile = read_json(source, profile_name)
    available = {name.split("/")[2] for name in inputs if name.startswith(".agents/skills/") and name.endswith("/SKILL.md")}
    selected = resolve_selection(config, profile, available, schema)
    version = read_json(source, "workflows/package-version.json")
    if set(version) != {"version"} or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", str(version.get("version"))):
        raise PackError("Invalid package version metadata")
    manual = set(config["skills"]["manualOnly"]) | (MANDATORY_MANUAL & set(selected))
    rendered_headers, rendered_ui = {}, {}
    for name in selected:
        front, body, fields = skill_header(inputs[".agents/skills/" + name + "/SKILL.md"], name)
        ui, source_manual = openai_ui(inputs.get(".agents/skills/" + name + "/agents/openai.yaml"), name)
        if source_manual or fields.get("disable-model-invocation") == "true":
            manual.add(name)
        if name in manual and fields.get("user-invocable") == "false":
            raise PackError("Manual-only Skill hides user invocation: " + name)
        front = re.sub(r"(?m)^disable-model-invocation:.*\n?", "", front)
        front += "\ndisable-model-invocation: " + ("true" if name in manual else "false")
        rendered_headers[name] = ("---\n" + front + "\n---\n" + body).encode("utf-8")
        rendered_ui[name] = render_openai(ui, name, name in manual)
    output = {".ai-workflow/skills/README.md": ("# 本仓能力索引\n\n" +
              "\n".join("- [" + name + "](" + name + "/SKILL.md)" +
                        ("（仅手动）" if name in manual else "") for name in selected) + "\n").encode("utf-8")}
    for name in selected:
        prefix = ".agents/skills/" + name + "/"
        if prefix + "SOURCE.md" in inputs and prefix + "LICENSE.txt" not in inputs:
            raise PackError("Skill attribution exists but required license is missing: " + name)
    for name, data in inputs.items():
        if not name.startswith(".agents/skills/"):
            destination = core_destination(name)
            output[destination] = rewrite_links(data, name, destination, selected) if name.endswith(".md") else data
            continue
        skill = name.split("/")[2]
        if skill not in selected:
            continue
        prefixes = [".ai-workflow/skills"]
        if "codex" in config["targets"]:
            prefixes.append(".agents/skills")
        for prefix in prefixes:
            destination = prefix + "/" + "/".join(name.split("/")[2:])
            if name.endswith("/agents/openai.yaml"):
                if prefix != ".claude/skills":
                    output[destination] = rendered_ui[skill]
            else:
                data = rendered_headers[skill] if name.endswith("/SKILL.md") else data
                output[destination] = rewrite_links(data, name, destination, selected) if name.endswith(".md") else data
    # Emit a sidecar even when an authoritative source has no UI metadata yet.
    for name in selected:
        for prefix in ([".ai-workflow/skills"] + ([".agents/skills"] if "codex" in config["targets"] else [])):
            output[prefix + "/" + name + "/agents/openai.yaml"] = rendered_ui[name]
    blocks = {"AGENTS.md": entry_body(config, profile, selected, manual),
              ".gitattributes": attributes_body(selected, config["targets"]),
              ".gitignore": "/.ai-workflow-write.lock\n/.ai-workflow-stage-*/\n**/.ai-workflow-replace-*\n"}
    if "claude" in config["targets"]:
        blocks["CLAUDE.md"] = "@AGENTS.md\n\n只使用当前仓库的 AI 入口；既有人工 Claude 约束仍适用。\n"
    records = [{"path": name, "sha256": file_sha(data), "kind": "file", "mode": "regular"} for name, data in sorted(output.items())]
    if "claude" in config["targets"]:
        for name in selected:
            path = ".claude/skills/" + name
            target = alias_target(path)
            records.append({"path": path, "sha256": sha(target.encode("utf-8")), "kind": "symlink", "mode": "symlink", "target": target})
    for name, body in sorted(blocks.items()):
        value = block_value(merge_block(None, name, body), name)
        records.append({"path": name, "sha256": sha(value), "kind": "block", "mode": "regular"})
    validate_links({**output, **{name: body.encode("utf-8") for name, body in blocks.items()}})
    source_records = [{"path": name, "sha256": sha(data)} for name, data in inputs.items()]
    lock = {"schemaVersion": 2, "repositoryId": config["repository"]["id"], "configSha256": sha(json_bytes(config)),
            "profile": config["profile"], "profileSha256": sha(inputs[profile_name]), "targets": sorted(config["targets"]),
            "skills": selected, "manualOnly": sorted(manual),
            "framework": {"version": version["version"], "ref": ref, "dirty": dirty,
                          "treeSha256": sha(json_bytes(source_records)), "files": source_records},
            "generator": {"name": "ai-pack", "version": 2, "sha256": sha(inputs["scripts/ai_pack.py"])},
            "hashPolicy": HASH_POLICY, "files": sorted(records, key=lambda item: item["path"]),
            "verification": {"clientRuntime": "not-run", "hostIsolation": "not-run"}}
    final_ref, _ = source_identity(source, allow_dirty=True)
    if final_ref != ref or catalog(source) != inputs:
        raise PackError("Framework source changed during generation; retry only after reviewing the new state")
    return output, blocks, lock


def make_config(source, repository_id, profile, targets, allow_dirty=False):
    ref, _ = source_identity(root_path(source), allow_dirty)
    config = {"schemaVersion": 1, "repository": {"id": repository_id, "root": "."},
              "framework": {"ref": ref}, "profile": profile, "targets": list(targets),
              "skills": {"enable": [], "disable": [], "manualOnly": []},
              "boundary": {"externalImplementation": "explicit-task-scope", "stateScope": "repository-worktree"},
              "tools": {"hooks": False, "mcp": False, "agents": False, "commands": False}}
    validate_config(config, config_schema(source))
    build_artifacts(source, config, allow_dirty)  # Validate the whole candidate without writing.
    return config


def plan_export(source, repo, allow_dirty=False, update_ref=False):
    source, repo = root_path(source), repository_root(repo)
    if source == repo:
        raise PackError("Do not export into the authoritative framework checkout")
    if read_optional(repo, WRITE_LOCK) is not None:
        raise PackError("Writer guard exists; inspect interrupted/concurrent transaction before continuing")
    original_config = read_required(repo, CONFIG)
    config = validate_config(read_json(repo, CONFIG), config_schema(source))
    if update_ref:
        config = copy.deepcopy(config)
        config["framework"]["ref"] = source_identity(source, allow_dirty)[0]
    output, blocks, lock = build_artifacts(source, config, allow_dirty)
    old_lock = load_lock(repo, source)
    if old_lock and old_lock["repositoryId"] != config["repository"]["id"]:
        raise PackError("Repository identity changed; do not adopt another repository's lock")
    verify_owned(repo, old_lock)
    previous = {} if old_lock is None else {item["path"]: item for item in old_lock["files"]}
    desired = {item["path"]: item for item in lock["files"]}
    if any(item["kind"] == "file" and name.startswith(".claude/skills/") and
           "/".join(name.split("/")[:3]) in desired for name, item in previous.items()):
        raise PackError("v1 Claude copies require an explicit reviewed migration before v2 symlinks; existing resources are preserved")
    changes, observed_files = {}, {}
    for name in sorted(set(previous) | set(desired)):
        before = read_entry(repo, name)
        observed_files[name] = before
        item = desired.get(name)
        if item is None:
            after = remove_block(before, name) if previous[name]["kind"] == "block" else None
        elif item["kind"] == "block":
            check_legacy_entry(before, name)
            if name not in previous and block_span(before, name) is not None:
                raise PackError("Managed marker without a prior ownership lock: " + name)
            after = merge_block(before, name, blocks[name])
        else:
            if before is not None and name not in previous:
                raise PackError("Unowned file collision: " + name)
            after = item["target"] if item["kind"] == "symlink" else output[name]
        same = before == after
        if before is not None and after is not None and item and item["kind"] == "file":
            same = file_sha(before) == file_sha(after)
        if not same:
            changes[name] = (before, after)
    before_lock = read_optional(repo, LOCK)
    observed_files[LOCK] = before_lock
    after_lock = pretty(lock)
    if before_lock is None or read_json(repo, LOCK) != lock:
        changes[LOCK] = (before_lock, after_lock)
    observed_files[CONFIG] = original_config
    if update_ref and read_json(repo, CONFIG) != config:
        changes[CONFIG] = (original_config, pretty(config))
    # No undeclared files are accepted inside a namespace about to become managed.
    prospective = {"files": lock["files"] + [x for x in previous.values() if x["path"] not in desired]}
    verify_namespace(repo, prospective)
    return {"repo": repo, "changes": changes, "observed": observed_files, "lock": lock}


def plan_summary(plan):
    groups = {"create": [], "update": [], "remove": []}
    for name, (before, after) in sorted(plan["changes"].items()):
        groups["create" if before is None else "remove" if after is None else "update"].append(name)
    return {"repository": str(plan["repo"]), "changes": groups, "changedFiles": len(plan["changes"]),
            "frameworkVersion": plan["lock"]["framework"]["version"],
            "frameworkRef": plan["lock"]["framework"]["ref"], "unreleasedSource": plan["lock"]["framework"]["dirty"],
            "verification": plan["lock"]["verification"],
            "meaning": "File generation only; no client, sandbox, business test, install, commit or publication implied."}


def _ensure_parents(path, repo, created):
    missing = []
    parent = path.parent
    while parent != repo and not parent.exists():
        missing.append(parent); parent = parent.parent
    for parent in reversed(missing):
        parent.mkdir(); created.append(parent)


def _replace_file(repo, name, data, created):
    path = safe_path(repo, name, allow_leaf_link=claude_alias(name))
    if data is None:
        path.unlink()
        return
    if isinstance(data, str) and (not claude_alias(name) or data != alias_target(name)):
        raise PackError("Unsupported symlink replacement: " + name)
    _ensure_parents(path, repo, created)
    # Keep both directory and suffix: Windows filter/virtual filesystems may
    # reject cross-type temporary renames with EXDEV/WinError 17. No copy fallback.
    handle, temporary = tempfile.mkstemp(prefix=".ai-workflow-replace-", suffix=path.suffix, dir=path.parent)
    try:
        if isinstance(data, str):
            os.close(handle)
            os.unlink(temporary)
            os.symlink(data, temporary, target_is_directory=True)
            os.replace(temporary, path)
            return
        with os.fdopen(handle, "wb") as stream:
            stream.write(data); stream.flush(); os.fsync(stream.fileno())
        mode = stat.S_IMODE(path.stat().st_mode) if path.exists() else 0o644
        os.chmod(temporary, mode)
        os.replace(temporary, path)
    finally:
        if os.path.lexists(temporary):
            os.unlink(temporary)


def apply_plan(plan):
    """Preflight + staged backups + per-file replace + exception rollback.

    A process crash/power loss is not a filesystem-wide atomic transaction.
    The persistent exclusive guard blocks another writer until human recovery.
    """
    repo = plan["repo"]
    if not plan["changes"]:
        return
    guard = safe_path(repo, WRITE_LOCK)
    descriptor = os.open(guard, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    try:
        stage = Path(tempfile.mkdtemp(prefix=".ai-workflow-stage-", dir=repo))
    except BaseException:
        os.close(descriptor)
        guard.unlink()
        raise
    completed, created, recovery_required = [], [], False
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(pretty({"stage": stage.name, "paths": sorted(plan["changes"]), "purpose": "Interrupted writer guard; not authorization"}))
            stream.flush(); os.fsync(stream.fileno())
        for name, expected in plan["observed"].items():
            if read_entry(repo, name) != expected:
                raise PackError("Concurrent change since planning: " + name)
        journal = []
        for index, (name, (before, after)) in enumerate(sorted(plan["changes"].items())):
            backup = str(index) + ".before"
            if before is not None:
                (stage / backup).write_bytes(entry_bytes(before))
            journal.append({"path": name, "before": backup if before is not None else None,
                            "beforeKind": "symlink" if isinstance(before, str) else "file",
                            "afterKind": "symlink" if isinstance(after, str) else "file",
                            "afterSha256": None if after is None else sha(entry_bytes(after))})
        (stage / "journal.json").write_bytes(pretty(journal))
        for name in sorted(plan["changes"], key=lambda key: (key == LOCK, key)):
            before, after = plan["changes"][name]
            if read_entry(repo, name) != before:
                raise PackError("Concurrent change before replacement: " + name)
            _replace_file(repo, name, after, created)
            completed.append(name)
    except BaseException as original:
        rollback_errors = []
        for name in reversed(completed):
            before, after = plan["changes"][name]
            try:
                if read_entry(repo, name) != after:
                    raise PackError("Concurrent change after replacement; preserving it")
                _replace_file(repo, name, before, created)
            except BaseException as exc:
                rollback_errors.append(name + ": " + str(exc))
        for directory in reversed(created):
            try:
                directory.rmdir()
            except OSError:
                pass
        if rollback_errors:
            recovery_required = True
            raise PackError("Rollback incomplete; preserve guard/backups at " + str(stage) + "; " + "; ".join(rollback_errors)) from original
        raise
    finally:
        if not recovery_required:
            import shutil
            shutil.rmtree(stage)
            guard.unlink()


def init_config(source, repo, repository_id, profile, targets, write=False, allow_dirty=False):
    source, repo = root_path(source), repository_root(repo)
    if source == repo:
        raise PackError("Do not initialize a consumer config in the framework source checkout")
    config = make_config(source, repository_id, profile, targets, allow_dirty)
    if write:
        if read_optional(repo, WRITE_LOCK) is not None:
            raise PackError("Writer guard exists")
        path = safe_path(repo, CONFIG)
        with path.open("xb") as stream:
            stream.write(pretty(config))
    return config


def validate_pack(repo, schema_root=ROOT, frozen=False):
    """Read-only integrity/shape check; no lock repair, Git, tool or network calls."""
    repo = root_path(repo)
    if read_optional(repo, WRITE_LOCK) is not None:
        raise PackError("Writer guard exists; package may be interrupted/inconsistent")
    config = validate_config(read_json(repo, CONFIG), config_schema(schema_root))
    lock = load_lock(repo, schema_root, required=True)
    for key, expected in (("repositoryId", config["repository"]["id"]), ("configSha256", sha(json_bytes(config))),
                          ("profile", config["profile"]), ("targets", sorted(config["targets"]))):
        if lock[key] != expected:
            raise PackError("Configuration drift: " + key + "; maintainer must review/regenerate")
    if lock["framework"]["ref"] != config["framework"]["ref"]:
        raise PackError("Pinned framework ref mismatch")
    if frozen and lock["framework"]["dirty"]:
        raise PackError("Unreleased/dirty framework cannot satisfy frozen-source check")
    verify_owned(repo, lock)
    owned = {x["path"] for x in lock["files"]}
    required = {core_destination(x) for x in CORE_FILES} | {"AGENTS.md", ".gitattributes", ".gitignore", ".ai-workflow/skills/README.md"}
    if "claude" in lock["targets"]:
        required.add("CLAUDE.md")
    if not required.issubset(owned):
        raise PackError("Lock omits required core/entry resources")
    profile_name = ".ai-workflow/workflows/profiles/" + config["profile"] + ".json"
    profile = read_json(repo, profile_name)
    available = {name.split("/")[2] for name in owned if name.startswith(".ai-workflow/skills/") and name.endswith("/SKILL.md")}
    selected = resolve_selection(config, profile, available | set(config["skills"]["disable"]), config_schema(schema_root))
    if selected != lock["skills"]:
        raise PackError("Locked skill selection mismatch")
    effective_manual = set(config["skills"]["manualOnly"]) | (MANDATORY_MANUAL & set(selected))
    for name in selected:
        canonical = ".ai-workflow/skills/" + name + "/SKILL.md"
        if canonical not in owned:
            raise PackError("Missing canonical Skill: " + name)
        _, _, fields = skill_header(read_required(repo, canonical), name)
        if fields.get("disable-model-invocation") == "true":
            effective_manual.add(name)
        if "codex" in config["targets"]:
            sidecar = ".agents/skills/" + name + "/agents/openai.yaml"
            native = ".agents/skills/" + name + "/SKILL.md"
            if sidecar not in owned or native not in owned:
                raise PackError("Missing Codex native resources: " + name)
            _, native_manual = openai_ui(read_required(repo, sidecar), name)
            if (name in effective_manual) != native_manual:
                raise PackError("Codex invocation policy mismatch: " + name)
        if "claude" in config["targets"]:
            native = ".claude/skills/" + name
            if lock["schemaVersion"] == 1:
                native += "/SKILL.md"
            if native not in owned:
                raise PackError("Missing Claude native Skill: " + name)
            if lock["schemaVersion"] == 1:
                _, _, native_fields = skill_header(read_required(repo, native), name)
            else:
                native_fields = fields
            if (name in effective_manual) != (native_fields.get("disable-model-invocation") == "true"):
                raise PackError("Claude invocation policy mismatch: " + name)
    if sorted(effective_manual) != lock["manualOnly"]:
        raise PackError("Locked manual-only selection mismatch")
    return {"repositoryId": lock["repositoryId"], "integrity": "passed", "managedFiles": len(lock["files"]),
            "frameworkVersion": lock["framework"]["version"], "frameworkRef": lock["framework"]["ref"],
            "unreleasedSource": lock["framework"]["dirty"], "verification": lock["verification"],
            "meaning": "Integrity/shape only. No authorization, signature/authenticity, native-client behavior or host isolation proof."}
