"""Synthetic rule-pack regression. No business repo, network, installs or host changes.

All Git writes are confined to disposable fixtures under the framework _work/.
Native-client discovery/triggering and MCP/OS sandbox behavior are NOT tested here.
"""

from contextlib import contextmanager
import copy
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import ai_pack as pack


def fixture_git(root, *args):
    env = os.environ.copy()
    env["GIT_OPTIONAL_LOCKS"] = "0"
    for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR"):
        env.pop(key, None)
    command = ["git", "-c", "core.fsmonitor=false", "-c", "commit.gpgsign=false",
               "-c", "core.hooksPath=" + str(root / "no-hooks"),
               "-c", "user.name=Synthetic Fixture", "-c", "user.email=fixture@example.invalid",
               "-C", str(root), *args]
    return subprocess.run(command, check=True, capture_output=True, env=env).stdout.decode("utf-8").strip()


def snapshot(root):
    return {path.relative_to(root).as_posix(): {"symlink": os.readlink(path)} if path.is_symlink() else path.read_bytes()
            for path in root.rglob("*") if path.is_file() or path.is_symlink()}


class PackTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if shutil.which("git") is None:
            raise unittest.SkipTest("Git unavailable; synthetic immutable-source tests cannot run")
        (ROOT / "_work").mkdir(exist_ok=True)
        cls.space = tempfile.TemporaryDirectory(prefix="ai-pack-tests-", dir=ROOT / "_work")
        cls.base = Path(cls.space.name)
        cls.source = cls.base / "framework"
        cls.source.mkdir()
        for name, data in pack.catalog(ROOT).items():
            path = cls.source / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        fixture_git(cls.source, "init", "-q", "-b", "fixture")
        fixture_git(cls.source, "add", "--", ".")
        fixture_git(cls.source, "commit", "-q", "-m", "Synthetic immutable framework source")
        cls.source_ref = fixture_git(cls.source, "rev-parse", "HEAD")
        cls.symlink_error = None
        probe = cls.base / "symlink-probe"
        try:
            probe.symlink_to(cls.source, target_is_directory=True)
            probe.unlink()
        except (OSError, NotImplementedError) as exc:
            cls.symlink_error = str(exc)
        targets = ["generic", "codex"] + (["claude"] if cls.symlink_error is None else [])
        cls.default_config = pack.make_config(cls.source, "synthetic-project", "java-service", targets)

    @classmethod
    def tearDownClass(cls):
        cls.space.cleanup()

    def setUp(self):
        self.case = tempfile.TemporaryDirectory(prefix="case-", dir=self.base)
        self.case_root = Path(self.case.name)
        self.repo = self.case_root / "repository"
        self.repo.mkdir()
        fixture_git(self.repo, "init", "-q", "-b", "fixture")
        self.config = copy.deepcopy(self.default_config)
        self.save_config()

    def tearDown(self):
        self.case.cleanup()

    def save_config(self, value=None):
        (self.repo / pack.CONFIG).write_bytes(pack.pretty(self.config if value is None else value))

    def plan(self, source=None, **kwargs):
        return pack.plan_export(source or self.source, self.repo, **kwargs)

    def generate(self, **kwargs):
        value = self.plan(**kwargs)
        pack.apply_plan(value)
        return value

    def validate(self, **kwargs):
        return pack.validate_pack(self.repo, **kwargs)

    def require_claude_links(self):
        if self.symlink_error is not None:
            self.skipTest("Directory symlink creation unavailable: " + self.symlink_error)
        if "claude" not in self.config["targets"]:
            self.config["targets"].append("claude")
            self.save_config()

    def rejected_config(self, mutate, message=None):
        value = copy.deepcopy(self.config)
        mutate(value)
        self.save_config(value)
        with self.assertRaises(pack.PackError) as raised:
            self.plan()
        if message:
            self.assertIn(message, str(raised.exception))

    @contextmanager
    def edit_source(self, name, data):
        path = self.source / name
        before = path.read_bytes() if path.exists() else None
        path.parent.mkdir(parents=True, exist_ok=True)
        if data is None:
            path.unlink()
        else:
            path.write_bytes(data)
        try:
            yield path
        finally:
            if before is None:
                if path.exists():
                    path.unlink()
            else:
                path.write_bytes(before)

    def source_clone(self):
        clone = self.case_root / "candidate-framework"
        fixture_git(self.case_root, "clone", "-q", "--no-hardlinks", str(self.source), str(clone))
        return clone

    def cli(self, script, *args, cwd=None, env=None):
        return subprocess.run([sys.executable, "-B", str(script), *map(str, args)], cwd=cwd or self.repo,
                              env=env, capture_output=True, encoding="utf-8", check=False)

    def test_complete_generation_is_deterministic_and_repeat_is_empty(self):
        plan = self.generate()
        self.assertGreater(len(plan["lock"]["files"]), 20)
        first = snapshot(self.repo)
        again = self.plan()
        self.assertEqual({}, again["changes"])
        self.assertEqual(first, snapshot(self.repo))
        self.assertEqual("passed", self.validate(frozen=True)["integrity"])
        self.assertEqual({"clientRuntime": "not-run", "hostIsolation": "not-run"}, plan["lock"]["verification"])

    def test_web_profile_uses_shared_skills_without_new_language_skill(self):
        self.config["profile"] = "web-client"; self.save_config()
        plan = self.generate()
        self.assertIn("references/web.md", (self.repo / "AGENTS.md").read_text(encoding="utf-8"))
        self.assertNotIn("web-review", plan["lock"]["skills"])
        self.assertEqual("passed", self.validate()["integrity"])

    def test_generic_target_does_not_register_native_skills(self):
        self.config["targets"] = ["generic"]; self.config["profile"] = "generic"; self.save_config()
        self.generate()
        self.assertFalse((self.repo / ".agents").exists())
        self.assertFalse((self.repo / ".claude").exists())
        self.assertTrue((self.repo / ".ai-workflow/skills/workflow-debug/SKILL.md").is_file())
        self.assertEqual("passed", self.validate()["integrity"])

    def test_codex_only_target(self):
        self.config["targets"] = ["codex"]; self.save_config(); self.generate()
        self.assertTrue((self.repo / ".agents/skills/workflow-debug/agents/openai.yaml").is_file())
        self.assertFalse((self.repo / "CLAUDE.md").exists())
        self.assertEqual("passed", self.validate()["integrity"])

    def test_claude_only_target(self):
        self.require_claude_links()
        self.config["targets"] = ["claude"]; self.save_config(); self.generate()
        self.assertTrue((self.repo / "CLAUDE.md").is_file())
        self.assertFalse((self.repo / ".agents").exists())
        alias = self.repo / ".claude/skills/workflow-debug"
        self.assertTrue(alias.is_symlink())
        self.assertEqual((self.repo / ".ai-workflow/skills/workflow-debug").resolve(), alias.resolve())
        self.assertEqual("passed", self.validate()["integrity"])

    def test_claude_plan_owns_only_relative_directory_aliases(self):
        self.config["targets"] = ["claude"]; self.save_config()
        plan = self.plan()
        aliases = [item for item in plan["lock"]["files"] if item["path"].startswith(".claude/skills/")]
        self.assertEqual(len(plan["lock"]["skills"]), len(aliases))
        for item in aliases:
            self.assertEqual("symlink", item["kind"])
            self.assertEqual("symlink", item["mode"])
            self.assertEqual(pack.alias_target(item["path"]), item["target"])
        self.assertEqual(2, plan["lock"]["schemaVersion"])
        virtual_files = {name: after for name, (_, after) in plan["changes"].items() if isinstance(after, bytes)}
        for item in aliases:
            canonical = ".ai-workflow/skills/" + item["path"].rsplit("/", 1)[1] + "/"
            for name, data in list(virtual_files.items()):
                if name.startswith(canonical):
                    virtual_files[item["path"] + "/" + name[len(canonical):]] = data
        pack.validate_links(virtual_files)

    def test_claude_link_creation_failure_rolls_back_without_copy_fallback(self):
        self.config["targets"] = ["claude"]; self.save_config()
        before = snapshot(self.repo)
        with patch.object(pack.os, "symlink", side_effect=PermissionError("synthetic symlink privilege missing")):
            with self.assertRaisesRegex(PermissionError, "symlink privilege"):
                self.generate()
        self.assertEqual(before, snapshot(self.repo))
        self.assertFalse((self.repo / pack.WRITE_LOCK).exists())

    def test_unowned_claude_directory_is_not_replaced(self):
        self.config["targets"] = ["claude"]; self.save_config()
        directory = self.repo / ".claude/skills/workflow-debug"
        directory.mkdir(parents=True)
        (directory / "human.md").write_text("preserve", encoding="utf-8")
        before = snapshot(self.repo)
        with self.assertRaisesRegex(pack.PackError, "collides with a directory"):
            self.plan()
        self.assertEqual(before, snapshot(self.repo))

    def test_windows_file_symlink_is_not_a_valid_claude_directory_alias(self):
        info = SimpleNamespace(st_mode=stat.S_IFLNK | 0o777, st_file_attributes=0x400)
        leaf = SimpleNamespace(lstat=lambda: info)
        with patch.object(pack, "safe_path", return_value=leaf), patch.object(pack.os, "readlink") as readlink:
            with self.assertRaisesRegex(pack.PackError, "must be a directory symlink"):
                pack.read_entry(self.repo, ".claude/skills/example")
            readlink.assert_not_called()
            info.st_file_attributes |= 0x10
            readlink.return_value = "../../.ai-workflow/skills/example"
            self.assertEqual(readlink.return_value, pack.read_entry(self.repo, ".claude/skills/example"))

    def test_posix_backslashes_do_not_alias_the_canonical_directory(self):
        raw = r"..\..\.ai-workflow\skills\example"
        leaf = SimpleNamespace(lstat=lambda: SimpleNamespace(st_mode=stat.S_IFLNK | 0o777))
        with patch.object(pack, "safe_path", return_value=leaf), patch.object(pack.os, "name", "posix"), \
                patch.object(pack.os, "readlink", return_value=raw):
            value = pack.read_entry(self.repo, ".claude/skills/example")
        self.assertEqual(raw, value)
        self.assertNotEqual(pack.sha(pack.alias_target(".claude/skills/example").encode("utf-8")),
                            pack.observed(value, ".claude/skills/example", "symlink"))

    def test_v1_claude_copies_stop_for_reviewed_migration(self):
        self.config["targets"] = ["claude"]; self.save_config()
        plan = self.plan()
        legacy = copy.deepcopy(plan["lock"])
        legacy["schemaVersion"] = legacy["generator"]["version"] = 1
        legacy["files"] = [item for item in legacy["files"] if item["kind"] != "symlink"]
        for name in list(plan["changes"]):
            if pack.claude_alias(name):
                del plan["changes"][name]
        for item in list(legacy["files"]):
            if item["path"].startswith(".ai-workflow/skills/") and item["path"] != ".ai-workflow/skills/README.md":
                name = item["path"].replace(".ai-workflow/skills/", ".claude/skills/", 1)
                data = plan["changes"][item["path"]][1]
                legacy["files"].append({**item, "path": name})
                plan["changes"][name] = (None, data)
        plan["changes"][pack.LOCK] = (None, pack.pretty(legacy))
        pack.apply_plan(plan)
        self.assertEqual("passed", self.validate()["integrity"])
        before = snapshot(self.repo)
        with self.assertRaisesRegex(pack.PackError, "reviewed migration"):
            self.plan()
        self.assertEqual(before, snapshot(self.repo))

    def test_claude_alias_cannot_redirect_to_another_directory(self):
        self.require_claude_links()
        self.generate()
        alias = self.repo / ".claude/skills/workflow-debug"
        outside = self.case_root / "outside"; outside.mkdir()
        (outside / "SKILL.md").write_text("outside must not be consumed", encoding="utf-8")
        alias.unlink(); alias.symlink_to(outside, target_is_directory=True)
        before = snapshot(self.repo)
        with self.assertRaisesRegex(pack.PackError, "Managed content changed"):
            self.validate()
        with self.assertRaisesRegex(pack.PackError, "Managed content changed"):
            self.plan()
        self.assertEqual(before, snapshot(self.repo))

    def test_lock_rejects_unsupported_symlink_targets_without_following_them(self):
        self.generate()
        original = pack.read_json(self.repo, pack.LOCK)
        for target in ("/outside", "../../other-project", "../../.ai-workflow/skills/other-skill"):
            lock = copy.deepcopy(original)
            lock["targets"] = sorted(set(lock["targets"]) | {"claude"})
            lock["files"] = [item for item in lock["files"] if item["path"] != ".claude/skills/workflow-debug"]
            lock["files"].append({"path": ".claude/skills/workflow-debug", "kind": "symlink", "mode": "symlink",
                                  "target": target, "sha256": pack.sha(target.encode("utf-8"))})
            (self.repo / pack.LOCK).write_bytes(pack.pretty(lock))
            with self.assertRaisesRegex(pack.PackError, "Invalid/overlapping Claude Skill alias"):
                pack.load_lock(self.repo, pack.ROOT)

    def test_empty_targets_rejected(self):
        self.rejected_config(lambda x: x.update(targets=[]), "must not be empty")

    def test_duplicate_targets_rejected(self):
        self.rejected_config(lambda x: x.update(targets=["codex", "codex"]), "duplicate")

    def test_unknown_target_rejected_instead_of_claiming_equivalent_control(self):
        self.rejected_config(lambda x: x.update(targets=["unverified-native-client"]), "invalid enum")

    def test_unknown_config_field_rejected(self):
        self.rejected_config(lambda x: x.update(autoAuthorize=True), "unknown field")

    def test_duplicate_json_key_rejected(self):
        data = pack.pretty(self.config).decode("utf-8").replace('"schemaVersion": 1,', '"schemaVersion": 1, "schemaVersion": 1,')
        (self.repo / pack.CONFIG).write_text(data, encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Duplicate JSON key"):
            self.plan()

    def test_schema_bool_is_not_integer_version(self):
        self.rejected_config(lambda x: x.update(schemaVersion=True), "expected")

    def test_unknown_schema_version_rejected(self):
        self.rejected_config(lambda x: x.update(schemaVersion=2), "invalid enum")

    def test_config_cannot_set_absolute_or_parent_root(self):
        for root in ("..", "../other", "D:/other", "/other"):
            with self.subTest(root=root):
                self.rejected_config(lambda x: x["repository"].update(root=root), "invalid enum")

    def test_floating_framework_reference_rejected(self):
        self.rejected_config(lambda x: x["framework"].update(ref="main"), "invalid format")

    def test_config_cannot_enable_generated_hooks_mcp_agents_or_commands(self):
        for key in self.config["tools"]:
            with self.subTest(key=key):
                self.rejected_config(lambda x: x["tools"].update({key: True}), "invalid enum")

    def test_unknown_skill_rejected(self):
        self.rejected_config(lambda x: x["skills"]["enable"].append("unknown-skill"), "Unknown skill")

    def test_enable_disable_conflict_rejected(self):
        def mutate(value):
            value["skills"]["enable"] = ["workflow-debug"]
            value["skills"]["disable"] = ["workflow-debug"]
        self.rejected_config(mutate, "both enabled and disabled")

    def test_manual_only_disabled_skill_rejected(self):
        def mutate(value):
            value["skills"]["disable"] = ["workflow-debug"]
            value["skills"]["manualOnly"] = ["workflow-debug"]
        self.rejected_config(mutate, "disabled/unselected")

    def test_missing_profile_rejected_without_global_fallback(self):
        self.rejected_config(lambda x: x.update(profile="nonexistent"), "missing")

    def test_human_entries_and_byte_order_mark_are_preserved(self):
        human = b"\xef\xbb\xbf# Project rules\r\n\r\nKeep existing conventions.\r\n"
        (self.repo / "AGENTS.md").write_bytes(human)
        (self.repo / "CLAUDE.md").write_bytes(b"# Human Claude rules\r\n")
        (self.repo / ".gitattributes").write_bytes(b"*.png binary\r\n")
        (self.repo / ".gitignore").write_bytes(b"existing-output/\r\n")
        self.generate()
        self.assertTrue((self.repo / "AGENTS.md").read_bytes().startswith(human))
        self.assertTrue((self.repo / ".gitattributes").read_bytes().startswith(b"*.png binary\r\n"))
        self.assertTrue((self.repo / ".gitignore").read_bytes().startswith(b"existing-output/\r\n"))
        with (self.repo / "AGENTS.md").open("ab") as stream:
            stream.write(b"\r\nHuman addition outside managed block.\r\n")
        self.assertEqual({}, self.plan()["changes"])
        self.assertEqual("passed", self.validate()["integrity"])

    def test_parent_rule_dependency_blocks_automatic_onboarding(self):
        for text in ("[rules](../WORKFLOW.md)", "@../AGENTS.md", "[facts](../evidence/templates/task-facts.json)"):
            with self.subTest(text=text):
                (self.repo / "AGENTS.md").write_text(text, encoding="utf-8")
                with self.assertRaisesRegex(pack.PackError, "parent framework"):
                    self.plan()
                self.assertEqual(text, (self.repo / "AGENTS.md").read_text(encoding="utf-8"))

    def test_unowned_marker_cannot_be_adopted(self):
        (self.repo / "AGENTS.md").write_bytes(pack.merge_block(None, "AGENTS.md", "Unowned marker"))
        with self.assertRaisesRegex(pack.PackError, "without a prior ownership"):
            self.plan()

    def test_duplicate_or_incomplete_managed_markers_rejected(self):
        for data in (b"<!-- ai-workflow:begin -->\nno end", pack.merge_block(None, "AGENTS.md", "x") * 2):
            with self.subTest(data=data):
                (self.repo / "AGENTS.md").write_bytes(data)
                with self.assertRaisesRegex(pack.PackError, "Ambiguous/incomplete"):
                    self.plan()

    def test_generated_file_edit_blocks_check_update_and_validator(self):
        self.generate()
        path = self.repo / ".ai-workflow/WORKFLOW.md"
        path.write_bytes(path.read_bytes() + b"\nManual edit\n")
        before = snapshot(self.repo)
        with self.assertRaisesRegex(pack.PackError, "Managed content changed"):
            self.plan()
        with self.assertRaisesRegex(pack.PackError, "Managed content changed"):
            self.validate()
        self.assertEqual(before, snapshot(self.repo))

    def test_managed_block_edit_is_not_hidden_by_human_content(self):
        self.generate()
        path = self.repo / "AGENTS.md"
        path.write_bytes(path.read_bytes().replace(b"synthetic-project", b"tampered-project"))
        with self.assertRaisesRegex(pack.PackError, "Managed content changed"):
            self.plan()

    def test_unowned_file_collision_is_preserved(self):
        path = self.repo / ".agents/skills/workflow-debug/SKILL.md"
        path.parent.mkdir(parents=True); path.write_text("human-owned", encoding="utf-8")
        with self.assertRaisesRegex(pack.PackError, "Unowned file collision"):
            self.plan()
        self.assertEqual("human-owned", path.read_text(encoding="utf-8"))
        self.assertFalse((self.repo / "AGENTS.md").exists())

    def test_other_named_project_skill_is_not_touched(self):
        path = self.repo / ".agents/skills/project-only/SKILL.md"
        path.parent.mkdir(parents=True); path.write_text("human-owned", encoding="utf-8")
        self.generate()
        self.assertEqual("human-owned", path.read_text(encoding="utf-8"))
        self.assertEqual("passed", self.validate()["integrity"])

    def test_extra_file_in_owned_namespace_is_not_deleted(self):
        self.generate()
        path = self.repo / ".ai-workflow/personal-notes.md"
        path.write_text("preserve me", encoding="utf-8")
        with self.assertRaisesRegex(pack.PackError, "Unowned file"):
            self.plan()
        self.assertEqual("preserve me", path.read_text(encoding="utf-8"))

    def test_disabling_skill_removes_only_owned_unchanged_files(self):
        self.generate()
        self.config["skills"]["disable"] = ["workflow-debug"]; self.save_config()
        self.generate()
        for prefix in (".ai-workflow/skills", ".agents/skills", ".claude/skills"):
            self.assertFalse((self.repo / prefix / "workflow-debug/SKILL.md").exists())
        self.assertEqual("passed", self.validate()["integrity"])

    def test_disabling_edited_skill_stops_without_deleting_it(self):
        self.generate()
        path = self.repo / ".agents/skills/workflow-debug/SKILL.md"
        path.write_bytes(path.read_bytes() + b"\nImportant edit\n")
        self.config["skills"]["disable"] = ["workflow-debug"]; self.save_config()
        with self.assertRaisesRegex(pack.PackError, "Managed content changed"):
            self.plan()
        self.assertIn(b"Important edit", path.read_bytes())

    def test_all_skills_can_be_disabled_without_broken_core_references(self):
        profile = pack.read_json(self.source, "workflows/profiles/java-service.json")
        self.config["skills"]["disable"] = profile["skills"]; self.save_config()
        value = self.generate()
        self.assertEqual([], value["lock"]["skills"])
        self.assertTrue((self.repo / ".ai-workflow/skills/README.md").is_file())
        self.assertEqual("passed", self.validate()["integrity"])

    def test_switching_off_claude_preserves_human_claude_rules(self):
        self.require_claude_links()
        (self.repo / "CLAUDE.md").write_text("Human rules\n", encoding="utf-8")
        self.generate()
        self.config["targets"] = ["codex"]; self.save_config(); self.generate()
        self.assertIn("Human rules", (self.repo / "CLAUDE.md").read_text(encoding="utf-8"))
        self.assertNotIn("ai-workflow:begin", (self.repo / "CLAUDE.md").read_text(encoding="utf-8"))
        self.assertEqual("passed", self.validate()["integrity"])

    def test_debug_native_policies_are_always_manual(self):
        value = self.generate()
        self.assertIn("workflow-debug", value["lock"]["manualOnly"])
        sidecar = (self.repo / ".agents/skills/workflow-debug/agents/openai.yaml").read_bytes()
        self.assertTrue(pack.openai_ui(sidecar, "workflow-debug")[1])
        _, _, fields = pack.skill_header((self.repo / ".ai-workflow/skills/workflow-debug/SKILL.md").read_bytes(), "workflow-debug")
        self.assertEqual("true", fields["disable-model-invocation"])
        self.assertNotEqual("false", fields.get("user-invocable"))

    def test_configuration_can_tighten_another_skill_to_manual(self):
        self.config["skills"]["manualOnly"] = ["workspace-change-review"]; self.save_config()
        value = self.generate()
        self.assertIn("workspace-change-review", value["lock"]["manualOnly"])
        self.assertEqual("passed", self.validate()["integrity"])

    def test_native_source_restriction_cannot_be_relaxed_by_empty_config(self):
        name = ".agents/skills/workspace-bug-diagnosis/SKILL.md"
        data = (self.source / name).read_bytes().replace(b"name: workspace-bug-diagnosis\n", b"name: workspace-bug-diagnosis\ndisable-model-invocation: true\n")
        with self.edit_source(name, data):
            value = self.generate(allow_dirty=True)
            self.assertIn("workspace-bug-diagnosis", value["lock"]["manualOnly"])
            self.assertEqual("passed", self.validate()["integrity"])

    def test_native_allowed_tools_and_hooks_are_rejected(self):
        name = ".agents/skills/workflow-debug/SKILL.md"
        original = (self.source / name).read_bytes()
        for field in (b"allowed-tools: Bash\n", b"hooks: {}\n", b"context: fork\n", b"agent: delegated\n"):
            with self.subTest(field=field):
                with self.edit_source(name, original.replace(b"name: workflow-debug\n", b"name: workflow-debug\n" + field)):
                    with self.assertRaisesRegex(pack.PackError, "Unsupported/duplicate native Skill field"):
                        self.plan(allow_dirty=True)

    def test_codex_source_dependencies_are_rejected(self):
        name = ".agents/skills/workflow-debug/agents/openai.yaml"
        with self.edit_source(name, (self.source / name).read_bytes() + b"dependencies:\n  tools: []\n"):
            with self.assertRaisesRegex(pack.PackError, "Unsupported native YAML"):
                self.plan(allow_dirty=True)

    def test_manual_skill_hiding_user_invocation_is_rejected(self):
        name = ".agents/skills/workflow-debug/SKILL.md"
        data = (self.source / name).read_bytes().replace(b"name: workflow-debug\n", b"name: workflow-debug\nuser-invocable: false\n")
        with self.edit_source(name, data):
            with self.assertRaisesRegex(pack.PackError, "hides user invocation"):
                self.plan(allow_dirty=True)

    def test_profile_reference_missing_fails_generation(self):
        with self.edit_source(".agents/skills/workspace-change-review/references/java.md", None):
            with self.assertRaisesRegex(pack.PackError, "Broken/outside"):
                self.plan(allow_dirty=True)

    def test_attributed_skill_missing_license_is_rejected(self):
        with self.edit_source(".agents/skills/workspace-bug-diagnosis/LICENSE.txt", None):
            with self.assertRaisesRegex(pack.PackError, "license is missing"):
                self.plan(allow_dirty=True)

    def test_unreviewed_binary_asset_is_rejected(self):
        with self.edit_source(".agents/skills/workflow-debug/unknown.png", b"synthetic-binary"):
            with self.assertRaisesRegex(pack.PackError, "Unsupported skill asset"):
                self.plan(allow_dirty=True)

    def test_crlf_bom_and_config_whitespace_do_not_create_false_drift(self):
        self.generate()
        path = self.repo / ".ai-workflow/WORKFLOW.md"
        path.write_bytes(b"\xef\xbb\xbf" + path.read_bytes().replace(b"\n", b"\r\n"))
        (self.repo / pack.CONFIG).write_bytes(b"\xef\xbb\xbf" + json.dumps(self.config, ensure_ascii=False).encode("utf-8"))
        self.assertEqual({}, self.plan()["changes"])
        self.assertEqual("passed", self.validate()["integrity"])

    def test_config_semantic_drift_does_not_rewrite_lock(self):
        self.generate()
        self.config["profile"] = "web-client"; self.save_config()
        before = (self.repo / pack.LOCK).read_bytes()
        with self.assertRaisesRegex(pack.PackError, "Configuration drift"):
            self.validate()
        self.assertEqual(before, (self.repo / pack.LOCK).read_bytes())

    def test_managed_file_missing_is_not_silently_repaired(self):
        self.generate()
        (self.repo / ".ai-workflow/WORKFLOW.md").unlink()
        with self.assertRaisesRegex(pack.PackError, "missing"):
            self.plan()

    def test_lock_cannot_claim_business_or_git_paths(self):
        self.generate()
        original = pack.read_json(self.repo, pack.LOCK)
        for name in ("src/business.py", "../outside.txt", ".ai-workflow/.git/config", ".ai-workflow/../../outside"):
            with self.subTest(name=name):
                lock = copy.deepcopy(original)
                lock["files"].append({"path": name, "sha256": "a" * 64, "kind": "file", "mode": "regular"})
                (self.repo / pack.LOCK).write_bytes(pack.pretty(lock))
                with self.assertRaises(pack.PackError):
                    self.validate()

    def test_lock_case_collisions_are_rejected(self):
        self.generate()
        lock = pack.read_json(self.repo, pack.LOCK)
        duplicate = copy.deepcopy(lock["files"][0]); duplicate["path"] = duplicate["path"].upper()
        lock["files"].append(duplicate)
        (self.repo / pack.LOCK).write_bytes(pack.pretty(lock))
        with self.assertRaisesRegex(pack.PackError, "case-colliding"):
            self.validate()

    def test_portable_path_rules_reject_reserved_and_ambiguous_paths(self):
        for name in ("/absolute", "../escape", "a//b", "a/./b", "a\\b", "C:/x", "a/NUL.txt", "a/name.", ".git/config"):
            with self.subTest(name=name):
                with self.assertRaises(pack.PackError):
                    pack.relative_name(name)
        self.assertEqual("a/b.md", str(pack.relative_name("a/b.md")))

    def test_portable_path_rejects_windows_invalid_characters(self):
        forbidden = '<>:"\\|?*' + "".join(chr(value) for value in range(32))
        for character in forbidden:
            for name in ("references/demo" + character + ".md", "demo" + character + "/guide.md"):
                with self.subTest(path=repr(name)):
                    with self.assertRaises(pack.PackError):
                        pack.relative_name(name)
        for name in ("references/接口 v2.md", "a/.hidden.md", "a/demo-final_2.md"):
            with self.subTest(path=name):
                self.assertEqual(name, str(pack.relative_name(name)))

    def test_portable_path_rejects_windows_device_variants(self):
        for stem in ("CON", "PRN", "AUX", "NUL", "CONIN$", "CONOUT$", "COM1", "LPT9", "COM¹", "COM²", "COM³", "LPT¹", "LPT²", "LPT³"):
            for suffix in ("", ".md", ".tar.gz", " .txt"):
                name = "references/" + stem.lower() + suffix
                with self.subTest(path=name):
                    with self.assertRaises(pack.PackError):
                        pack.relative_name(name)
        for name in ("references/COM10.md", "references/LPT0.txt", "references/COM⁴.md", "references/CON-guide.md"):
            with self.subTest(path=name):
                self.assertEqual(name, str(pack.relative_name(name)))

    def test_nonportable_source_resource_stops_before_target_changes(self):
        before = snapshot(self.repo)
        original_walk = pack.walk_files
        for filename in ("demo?.md", "COM¹.txt"):
            bad = ".agents/skills/workspace-change-review/references/" + filename
            # Model a Linux source listing on every host; do not ask Windows
            # to create a filename that its filesystem cannot represent.
            def listed(root, directory):
                return [bad] if directory == ".agents/skills" else original_walk(root, directory)
            with self.subTest(resource=bad), patch.object(pack, "walk_files", side_effect=listed):
                with self.assertRaisesRegex(pack.PackError, "Non-portable path|Reserved Windows path"):
                    self.plan()
            self.assertEqual(before, snapshot(self.repo))

    def test_new_repository_identity_cannot_adopt_previous_lock(self):
        self.generate()
        self.config["repository"]["id"] = "another-project"; self.save_config()
        with self.assertRaisesRegex(pack.PackError, "identity changed"):
            self.plan()

    def test_writer_guard_blocks_generation_and_is_not_removed(self):
        (self.repo / pack.WRITE_LOCK).write_text("interrupted", encoding="utf-8")
        with self.assertRaisesRegex(pack.PackError, "Writer guard"):
            self.plan()
        with self.assertRaisesRegex(pack.PackError, "Writer guard"):
            self.validate()
        self.assertEqual("interrupted", (self.repo / pack.WRITE_LOCK).read_text(encoding="utf-8"))

    def test_concurrent_change_after_plan_is_preserved(self):
        value = self.plan()
        (self.repo / pack.CONFIG).write_bytes((self.repo / pack.CONFIG).read_bytes() + b" ")
        before = snapshot(self.repo)
        with self.assertRaisesRegex(pack.PackError, "Concurrent change"):
            pack.apply_plan(value)
        self.assertEqual(before, snapshot(self.repo))
        self.assertFalse((self.repo / pack.WRITE_LOCK).exists())

    def test_mid_write_failure_rolls_back_and_removes_only_owned_staging(self):
        value = self.plan(); before = snapshot(self.repo)
        original, calls = pack._replace_file, [0]
        def fail_once(*args):
            calls[0] += 1
            if calls[0] == 5:
                raise OSError("synthetic write failure")
            return original(*args)
        with patch.object(pack, "_replace_file", side_effect=fail_once):
            with self.assertRaisesRegex(OSError, "synthetic write failure"):
                pack.apply_plan(value)
        self.assertEqual(before, snapshot(self.repo))
        self.assertFalse((self.repo / pack.WRITE_LOCK).exists())
        self.assertEqual([], list(self.repo.glob(".ai-workflow-stage-*")))

    def test_replacements_are_staged_in_the_destination_directory(self):
        value = self.plan(); original = pack.os.replace
        def same_directory(source, target):
            self.assertEqual(Path(source).parent, Path(target).parent)
            self.assertEqual(Path(source).suffix, Path(target).suffix)
            return original(source, target)
        with patch.object(pack.os, "replace", side_effect=same_directory):
            pack.apply_plan(value)
        self.assertEqual("passed", self.validate()["integrity"])
        self.assertFalse(any(self.repo.rglob(".ai-workflow-replace-*")))

    def test_staging_creation_failure_does_not_leave_empty_guard(self):
        value = self.plan()
        with patch.object(pack.tempfile, "mkdtemp", side_effect=OSError("synthetic full disk")):
            with self.assertRaises(OSError):
                pack.apply_plan(value)
        self.assertFalse((self.repo / pack.WRITE_LOCK).exists())

    def test_incomplete_rollback_preserves_guard_and_backups(self):
        value = self.plan(); original, calls = pack._replace_file, [0]
        def fail_write_and_recovery(*args):
            calls[0] += 1
            if calls[0] >= 3:
                raise OSError("synthetic write and rollback failure")
            return original(*args)
        with patch.object(pack, "_replace_file", side_effect=fail_write_and_recovery):
            with self.assertRaisesRegex(pack.PackError, "Rollback incomplete"):
                pack.apply_plan(value)
        self.assertTrue((self.repo / pack.WRITE_LOCK).is_file())
        stages = list(self.repo.glob(".ai-workflow-stage-*"))
        self.assertEqual(1, len(stages)); self.assertTrue((stages[0] / "journal.json").is_file())

    def test_readonly_tools_leave_file_and_git_snapshots_unchanged(self):
        self.generate(); before = snapshot(self.repo)
        self.validate(frozen=True); self.plan()
        self.assertEqual(before, snapshot(self.repo))
        self.assertFalse(any(self.repo.rglob("__pycache__")))

    def test_source_tree_is_unchanged_by_export(self):
        before = snapshot(self.source)
        self.generate()
        self.assertEqual(before, snapshot(self.source))

    def test_framework_cannot_be_exported_into_itself(self):
        with self.assertRaisesRegex(pack.PackError, "authoritative framework"):
            pack.plan_export(self.source, self.source)

    def test_subdirectory_is_not_treated_as_repository_root(self):
        child = self.repo / "subdirectory"; child.mkdir()
        with self.assertRaisesRegex(pack.PackError, "actual Git worktree root"):
            pack.plan_export(self.source, child)

    def test_symlink_managed_parent_is_rejected_without_reading_outside(self):
        outside = self.case_root / "outside"; outside.mkdir()
        secret = outside / "SKILL.md"; secret.write_text("synthetic outside data", encoding="utf-8")
        link = self.repo / ".agents"
        try:
            link.symlink_to(outside, target_is_directory=True)
        except (OSError, NotImplementedError) as exc:
            self.skipTest("Symlink creation unavailable: " + str(exc))
        try:
            with self.assertRaisesRegex(pack.PackError, "Link/junction"):
                self.plan()
            self.assertEqual("synthetic outside data", secret.read_text(encoding="utf-8"))
        finally:
            link.unlink()

    def test_hard_link_entry_is_rejected(self):
        outside = self.case_root / "outside.md"; outside.write_text("synthetic outside", encoding="utf-8")
        target = self.repo / "AGENTS.md"
        try:
            os.link(outside, target)
        except (OSError, NotImplementedError) as exc:
            self.skipTest("Hard-link creation unavailable: " + str(exc))
        with self.assertRaisesRegex(pack.PackError, "Hard-linked"):
            self.plan()
        self.assertEqual("synthetic outside", outside.read_text(encoding="utf-8"))

    @unittest.skipUnless(os.name == "nt", "Windows junction behavior requires a Windows host")
    def test_windows_junction_is_rejected_before_traversal(self):
        outside = self.case_root / "outside"; outside.mkdir()
        link = self.repo / ".agents"
        result = subprocess.run(["cmd.exe", "/d", "/c", "mklink", "/J", str(link), str(outside)], capture_output=True)
        if result.returncode:
            self.skipTest("Windows junction creation unavailable: " + result.stderr.decode(errors="replace"))
        try:
            with self.assertRaisesRegex(pack.PackError, "Link/junction"):
                self.plan()
        finally:
            os.rmdir(link)  # Remove only the junction itself, never the destination.

    def test_dirty_source_requires_explicit_rehearsal_and_frozen_rejects_it(self):
        name = "workflows/package-version.json"
        with self.edit_source(name, b'{"version":"0.1.1"}\n'):
            with self.assertRaisesRegex(pack.PackError, "unreleased changes"):
                self.plan()
            value = self.generate(allow_dirty=True)
            self.assertTrue(value["lock"]["framework"]["dirty"])
            self.assertEqual("passed", self.validate()["integrity"])
            with self.assertRaisesRegex(pack.PackError, "Unreleased/dirty"):
                self.validate(frozen=True)

    def test_ignored_untracked_source_is_not_mislabelled_frozen(self):
        source = self.source_clone()
        name = ".agents/skills/workflow-debug/ignored.md"
        with (source / ".git/info/exclude").open("a", encoding="utf-8") as stream:
            stream.write("\n" + name + "\n")
        (source / name).write_text("Synthetic ignored input", encoding="utf-8")
        with self.assertRaisesRegex(pack.PackError, "do not match pinned commit"):
            self.plan(source=source)
        self.assertTrue(self.plan(source=source, allow_dirty=True)["lock"]["framework"]["dirty"])

    def test_assume_unchanged_source_is_checked_against_commit_blobs(self):
        source = self.source_clone()
        name = "workflows/package-version.json"
        fixture_git(source, "update-index", "--assume-unchanged", "--", name)
        (source / name).write_text('{"version":"0.1.1"}\n', encoding="utf-8")
        with self.assertRaisesRegex(pack.PackError, "do not match pinned commit"):
            self.plan(source=source)

    def test_different_source_generator_is_rejected_before_target_changes(self):
        source = self.source_clone()
        name = "scripts/ai_pack.py"
        path = source / name
        path.write_bytes(path.read_bytes().replace("## 仓内 AI 工作流".encode("utf-8"), b"## Different generator"))
        fixture_git(source, "add", "--", name)
        fixture_git(source, "commit", "-q", "-m", "Distinct generator behavior")
        before = snapshot(self.repo)
        with self.assertRaisesRegex(pack.PackError, "executing generator"):
            self.plan(source=source, update_ref=True)
        self.assertEqual(before, snapshot(self.repo))

    def test_hidden_tracked_policy_deletion_cannot_relax_source_restriction(self):
        source = self.source_clone()
        name = ".agents/skills/workspace-bug-diagnosis/agents/openai.yaml"
        path = source / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("policy:\n  allow_implicit_invocation: false\n", encoding="utf-8")
        fixture_git(source, "add", "--", name)
        fixture_git(source, "commit", "-q", "-m", "Manual source restriction")
        self.assertIn("workspace-bug-diagnosis", self.plan(source=source, update_ref=True)["lock"]["manualOnly"])
        for flag in ("skip-worktree", "assume-unchanged"):
            with self.subTest(flag=flag):
                fixture_git(source, "update-index", "--" + flag, "--", name)
                data = path.read_bytes(); path.unlink()
                self.assertEqual("", fixture_git(source, "status", "--porcelain=v1"))
                before = snapshot(self.repo)
                with self.assertRaisesRegex(pack.PackError, "do not match pinned commit"):
                    self.plan(source=source, update_ref=True)
                self.assertTrue(self.plan(source=source, update_ref=True, allow_dirty=True)["lock"]["framework"]["dirty"])
                self.assertEqual(before, snapshot(self.repo))
                path.write_bytes(data)
                fixture_git(source, "update-index", "--no-" + flag, "--", name)

    def test_different_source_helper_is_not_attributed_to_running_generator(self):
        source = self.source_clone()
        name = "scripts/workflow.py"
        with (source / name).open("ab") as stream:
            stream.write(b"\n# Distinct helper version\n")
        fixture_git(source, "add", "--", name)
        fixture_git(source, "commit", "-q", "-m", "Distinct generator helper")
        with self.assertRaisesRegex(pack.PackError, "executing generator: scripts/workflow.py"):
            self.plan(source=source, update_ref=True)

    def test_supported_skill_yaml_is_serialized_without_losing_flags(self):
        data = ("---\nname: example\ndescription: " + json.dumps('Colon: and # hash, escaped "quote", \u0085\u2028\u2029\ufffe\uffff') +
                "\nmetadata:\n  author: 'Team''s method'\ndisable-model-invocation: true\n---\nBody\n").encode("utf-8")
        front, body, fields = pack.skill_header(data, "example")
        self.assertFalse(any(char in front for char in "\u0085\u2028\u2029\ufffe\uffff"))
        self.assertEqual("true", fields["disable-model-invocation"])
        self.assertEqual("Team's method", fields["metadata"]["author"])
        self.assertEqual(fields, pack.skill_header(("---\n" + front + "\n---\n" + body).encode("utf-8"), "example")[2])

    def test_malformed_skill_yaml_is_rejected_before_target_changes(self):
        name = ".agents/skills/workflow-debug/SKILL.md"
        original = (self.source / name).read_bytes()
        for invalid in (b'description: "unterminated', b'description: unquoted: colon', b'metadata: [',
                        'description: "raw\ufffe"'.encode("utf-8"), 'description: "raw\uffff"'.encode("utf-8")):
            with self.subTest(invalid=invalid):
                data = original.replace(b"name: workflow-debug\n", b"name: workflow-debug\n" + invalid + b"\n")
                if invalid.startswith(b"description:"):
                    lines = data.splitlines(keepends=True)
                    seen = False
                    data = b""
                    for line in lines:
                        if line.startswith(b"description:"):
                            if seen:
                                continue
                            seen = True
                        data += line
                before = snapshot(self.repo)
                with self.edit_source(name, data):
                    with self.assertRaisesRegex(pack.PackError, "frontmatter"):
                        self.plan(allow_dirty=True)
                self.assertEqual(before, snapshot(self.repo))

    def test_source_changes_during_render_are_detected(self):
        original, calls = pack.catalog, [0]
        def changed_catalog(root):
            value = original(root); calls[0] += 1
            if calls[0] == 2:
                value["README.md"] += b"\nSynthetic concurrent change\n"
            return value
        with patch.object(pack, "catalog", side_effect=changed_catalog):
            with self.assertRaisesRegex(pack.PackError, "changed during generation"):
                self.plan()
        self.assertFalse((self.repo / pack.LOCK).exists())

    def test_upgrade_preview_apply_and_rollback_are_consistent(self):
        self.generate(); original_lock = (self.repo / pack.LOCK).read_bytes()
        candidate = self.source_clone()
        (candidate / "workflows/package-version.json").write_text('{"version":"0.1.1"}\n', encoding="utf-8")
        fixture_git(candidate, "add", "--", "workflows/package-version.json")
        fixture_git(candidate, "commit", "-q", "-m", "Synthetic candidate version")
        with self.assertRaisesRegex(pack.PackError, "Pinned framework.ref differs"):
            self.plan(source=candidate)
        before = snapshot(self.repo)
        value = self.plan(source=candidate, update_ref=True)
        self.assertEqual(before, snapshot(self.repo))
        pack.apply_plan(value)
        self.assertEqual("0.1.1", self.validate(frozen=True)["frameworkVersion"])
        self.assertEqual(fixture_git(candidate, "rev-parse", "HEAD"), pack.read_json(self.repo, pack.CONFIG)["framework"]["ref"])
        pack.apply_plan(self.plan(update_ref=True))
        self.assertEqual(original_lock, (self.repo / pack.LOCK).read_bytes())
        self.assertEqual("passed", self.validate(frozen=True)["integrity"])

    def test_init_preview_does_not_write_and_init_never_overwrites(self):
        (self.repo / pack.CONFIG).unlink()
        value = pack.init_config(self.source, self.repo, "preview-project", "generic", ["generic"])
        self.assertFalse((self.repo / pack.CONFIG).exists())
        self.assertEqual("preview-project", value["repository"]["id"])
        pack.init_config(self.source, self.repo, "preview-project", "generic", ["generic"], write=True)
        before = (self.repo / pack.CONFIG).read_bytes()
        with self.assertRaises(FileExistsError):
            pack.init_config(self.source, self.repo, "other-project", "generic", ["generic"], write=True)
        self.assertEqual(before, (self.repo / pack.CONFIG).read_bytes())

    def test_cli_plan_check_and_validate_have_readonly_exit_contracts(self):
        script = self.source / "scripts/export_ai_pack.py"
        before = snapshot(self.repo)
        result = self.cli(script, "plan", "--repo", self.repo)
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertFalse(json.loads(result.stdout)["applied"])
        result = self.cli(script, "check", "--repo", self.repo)
        self.assertEqual(1, result.returncode, result.stdout + result.stderr)
        self.assertEqual(before, snapshot(self.repo))
        result = self.cli(script, "apply", "--repo", self.repo)
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual(0, self.cli(script, "check", "--repo", self.repo).returncode)
        result = self.cli(self.repo / ".ai-workflow/scripts/validate_ai_pack.py", "--repo", self.repo, "--frozen")
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual("not-run", json.loads(result.stdout)["verification"]["hostIsolation"])

    def test_independent_clone_validates_without_framework_or_global_resources(self):
        self.generate()
        fixture_git(self.repo, "add", "--", ".")
        fixture_git(self.repo, "commit", "-q", "-m", "Synthetic ordinary-file package")
        clone = self.case_root / "independent"
        fixture_git(self.case_root, "-c", "core.symlinks=true", "clone", "-q", "--no-hardlinks", str(self.repo), str(clone))
        modes = fixture_git(clone, "ls-files", "--stage")
        links = [line.split("\t")[1] for line in modes.splitlines() if line.startswith("120000 ")]
        expected = [".claude/skills/" + name for name in self.plan()["lock"]["skills"]] if "claude" in self.config["targets"] else []
        self.assertEqual(sorted(expected), sorted(links))
        empty_home = self.case_root / "empty-home"; empty_home.mkdir()
        env = os.environ.copy(); env.update(HOME=str(empty_home), USERPROFILE=str(empty_home), PYTHONPATH="", PYTHONNOUSERSITE="1")
        hidden = self.base / "framework-hidden"
        self.source.rename(hidden)
        try:
            result = self.cli(clone / ".ai-workflow/scripts/validate_ai_pack.py", "--repo", clone, "--frozen", cwd=clone, env=env)
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertFalse(any(clone.rglob("__pycache__")))
        finally:
            hidden.rename(self.source)

    def test_forged_runtime_passed_declaration_is_rejected(self):
        self.generate(); lock = pack.read_json(self.repo, pack.LOCK)
        lock["verification"]["hostIsolation"] = "passed"
        (self.repo / pack.LOCK).write_bytes(pack.pretty(lock))
        with self.assertRaisesRegex(pack.PackError, "invalid enum"):
            self.validate()


if __name__ == "__main__":
    unittest.main()
