"""Exercises configured spec naming through the MCP and Gateway entry points."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

MCP_ROOT = Path(__file__).resolve().parents[4] / "mcp-server"


class TestSpecRootInterfaces(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.temporary = Path(directory.name).resolve()
        self.project = self.temporary / "project"
        self.home = self.temporary / "home"
        self.home.mkdir()
        config = self.project / ".solid-coder" / "config.toml"
        config.parent.mkdir(parents=True)
        config.write_text(
            '[specs]\nprefix = ""\nextension = ".story"\nnumber_width = 3\n',
            encoding="utf-8",
        )
        self.specs_root = ".agents/specs"
        self.epic = self.project / self.specs_root / "001-epic" / "001.story"
        self.feature = self.epic.parent / "features" / "002-feature" / "002.story"
        self.feature.parent.mkdir(parents=True)
        self.epic.write_text(
            "---\nnumber: 001\nfeature: Parent\ntype: epic\nstatus: ready\n---\nParent body\n",
            encoding="utf-8",
        )
        self.feature.write_text(
            "---\nnumber: 002\nfeature: Child\nparent: 001\ntype: feature\nstatus: ready\n---\nChild body\n",
            encoding="utf-8",
        )

    def test_query_selects_explicit_root(self):
        result = self._mcp("query_specs", action="scan", specs_root=self.specs_root)
        self.assertEqual(
            {spec["number"] for spec in json.loads(result)}, {"001", "002"}
        )

    def test_configured_tree_wins_over_duplicate_spec_from_nested_cwd(self):
        nested = self.project / "ios"
        self._add_nested_duplicate(nested)
        config = self.project / ".solid-coder" / "config.toml"
        config.write_text(
            config.read_text(encoding="utf-8") + 'root = ".agents/specs"\n',
            encoding="utf-8",
        )
        context = self._mcp("load_spec_context", cwd=nested, spec_number="001")
        self.assertIn("Parent body", context)
        self.assertNotIn("Wrong body", context)

        parsed = json.loads(
            self._mcp("parse_spec", cwd=nested, file_path=str(self.feature))
        )
        self.assertEqual(parsed["_specs_root"], str(self.project / self.specs_root))
        self.assertEqual(parsed["parent"], "001")

    def test_repository_default_wins_over_nested_conventional_tree(self):
        nested = self.project / "ios"
        self._add_nested_duplicate(nested)

        context = self._mcp("load_spec_context", cwd=nested, spec_number="001")

        self.assertIn("Parent body", context)
        self.assertNotIn("Wrong body", context)

    def test_absolute_default_is_registered_without_following_target_root_config(self):
        spec = self._alternate_spec()
        config = self.project / ".solid-coder" / "config.local.toml"
        config.write_text(
            f"[specs]\nroot = {json.dumps(str(spec.parent))}\n", encoding="utf-8"
        )
        target_config = spec.parent / ".solid-coder" / "config.toml"
        target_config.parent.mkdir()
        target_config.write_text(
            '[specs]\nprefix = ""\nextension = ".story"\nroot = "wrong"\n',
            encoding="utf-8",
        )
        self.assertEqual(self._permission(spec), "ask")
        gateway = self._run("gateway.py", "load_spec_context", "--spec", "001")
        self.assertEqual(gateway.returncode, 0, gateway.stderr)
        self.assertIn("Parent body", gateway.stdout)
        self.assertEqual(self._permission(spec), "allow")
        self.assertEqual(self._permission(self.epic), "ask")

    def test_user_root_project_override_and_local_reset(self):
        (self.project / ".git").touch()
        nested = self.project / "ios"
        local = nested / ".solid-coder" / "config.local.toml"
        local.parent.mkdir(parents=True)
        user = self.home / ".config" / "solid-coder" / "config.toml"
        user.parent.mkdir(parents=True)
        self._write_root_config(user, "user-specs")
        for folder, number in (("user-specs", "007"), ("project-specs", "012")):
            root = self.project / folder
            root.mkdir()
            (root / "Spec.md").write_text(
                f"---\nnumber: {number}\n---\n", encoding="utf-8"
            )
        self.assertEqual(
            json.loads(self._mcp("query_specs", cwd=nested, action="next-number")),
            {"next": "008"},
        )
        project_local = self.project / ".solid-coder" / "config.local.toml"
        self._write_root_config(project_local, "project-specs")
        self.assertEqual(
            json.loads(self._mcp("query_specs", cwd=nested, action="next-number")),
            {"next": "013"},
        )
        self._write_root_config(local, "")
        self.assertEqual(
            json.loads(self._mcp("query_specs", cwd=nested, action="next-number")),
            {"next": "003"},
        )

    def test_default_creation_stays_at_nearest_git_root(self):
        nested_repo = self.project / "ios"
        cwd = nested_repo / "Sources"
        cwd.mkdir(parents=True)
        (nested_repo / ".git").touch()
        (self.project / ".claude" / "specs").mkdir(parents=True)
        result = self._run(
            "../skills/build-spec/scripts/build-spec-query.py",
            "resolve-path",
            "epic",
            "SPEC-001",
            "new",
            cwd=cwd,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        expected = nested_repo / ".claude/specs/SPEC-001-new/Spec.md"
        self.assertEqual(json.loads(result.stdout), {"path": str(expected)})

    def test_query_still_accepts_root_in_args(self):
        result = self._mcp(
            "query_specs", action="next-number", args=["--specs-root", self.specs_root]
        )
        self.assertEqual(json.loads(result), {"next": "003"})

    def test_root_folder_alias_selects_same_tree_at_every_entry_point(self):
        folder = self.project / self.specs_root
        gateway = self._run(
            "gateway.py",
            "load_spec_context",
            "--spec",
            "002",
            "--root-folder",
            str(folder),
        )
        self.assertEqual(gateway.returncode, 0, gateway.stderr)
        self.assertIn("Parent body", gateway.stdout)
        for script in ("find-spec", "build-spec"):
            with self.subTest(script=script):
                result = self._run(
                    f"../skills/{script}/scripts/{script}-query.py",
                    "next-number",
                    "--root-folder",
                    self.specs_root,
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(json.loads(result.stdout), {"next": "003"})
        result = self._mcp(
            "query_specs", action="next-number", args=["--root-folder", self.specs_root]
        )
        self.assertEqual(json.loads(result), {"next": "003"})

    def test_root_flags_reject_missing_and_competing_paths(self):
        find = "../skills/find-spec/scripts/find-spec-query.py"
        for flags in (
            ("--root-folder",),
            ("--specs-root", "--root-folder", self.specs_root),
            ("--specs-root", "other", "--root-folder", self.specs_root),
        ):
            with self.subTest(flags=flags):
                script = self._run(find, "scan", *flags)
                gateway = self._run(
                    "gateway.py", "load_spec_context", "--spec", "002", *flags
                )
                for result in (script, gateway):
                    self.assertEqual(result.returncode, 1)
                    self.assertRegex(
                        result.stderr, "requires a path|Conflicting spec root"
                    )
        result = self._mcp(
            "query_specs",
            action="scan",
            args=["--root-folder", "other"],
            specs_root=self.specs_root,
        )
        self.assertIn("Conflicting spec root", result)
        result = self._run(
            "gateway.py",
            "query_specs",
            "--action",
            "next-number",
            "--specs-root",
            self.specs_root,
            f"--root-folder={self.project / self.specs_root}",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), {"next": "003"})

    def test_query_prefers_explicit_root_over_legacy_flag(self):
        result = self._mcp(
            "query_specs",
            action="resolve-path",
            args=["--specs-root", "alternate", "epic", "003", "new"],
            specs_root=self.specs_root,
        )
        expected = self.project / self.specs_root / "003-new" / "003.story"
        self.assertEqual(json.loads(result), {"path": str(expected.resolve())})

    def test_mcp_tools_advertise_root_override(self):
        result = self._rpc("tools/list", {})
        tools = {tool["name"]: tool for tool in result["tools"]}
        for tool in ("query_specs", "parse_spec", "load_spec_context"):
            self.assertIn("specs_root", tools[tool]["inputSchema"]["properties"])
        self.assertNotIn("update_spec_status", tools)

    def test_parse_retains_number_parent_and_source(self):
        result = json.loads(
            self._mcp(
                "parse_spec", file_path=str(self.feature), specs_root=self.specs_root
            )
        )
        self.assertEqual(result["number"], "002")
        self.assertEqual(result["parent"], "001")
        self.assertEqual(result["_source"], str(self.feature.resolve()))

    def test_parse_preserves_explicit_markdown_support(self):
        markdown = self.feature.with_name("instructions.md")
        markdown.write_text(self.feature.read_text(encoding="utf-8"), encoding="utf-8")
        result = json.loads(self._mcp("parse_spec", file_path=str(markdown)))
        self.assertEqual(result["number"], "002")

    def test_parse_uses_the_spec_tree_config_for_conventional_paths(self):
        nested_config = self.feature.parent / ".solid-coder" / "config.local.toml"
        nested_config.parent.mkdir()
        nested_config.write_text('[specs]\nextension = ".note"\n', encoding="utf-8")
        result = json.loads(self._mcp("parse_spec", file_path=str(self.feature)))
        self.assertEqual(result["number"], "002")
        unrecognized = self.feature.rename(self.feature.with_suffix(".note"))
        error = self._mcp("parse_spec", file_path=str(unrecognized))
        self.assertIn("does not match any recognized spec filename", error)

    def test_parse_reports_mismatched_numbers(self):
        mismatch = self.feature.rename(self.feature.with_name("005.story"))
        result = self._mcp("parse_spec", file_path=str(mismatch))
        self.assertIn(str(mismatch), result)
        self.assertIn("filename has '005'", result)
        self.assertIn("frontmatter has '002'", result)
        self.assertNotIn("frontmatter block", result)

    def test_load_infers_root_from_file(self):
        result = self._mcp("load_spec_context", file_path=str(self.feature))
        self.assertIn("Parent body", result)
        self.assertIn("Child body", result)

    def test_load_uses_explicit_root_over_inferred_root(self):
        selected_root = self.project / "product" / "requirements"
        selected = selected_root / self.epic.parent.name / self.epic.name
        selected.parent.mkdir(parents=True)
        selected.write_text(
            self.epic.read_text(encoding="utf-8").replace(
                "Parent body", "Selected body"
            ),
            encoding="utf-8",
        )
        result = self._mcp(
            "load_spec_context", file_path=str(self.epic), specs_root=str(selected_root)
        )
        self.assertIn("Selected body", result)

    def test_gateway_loads_ancestry_from_selected_root(self):
        result = self._run(
            "gateway.py",
            "load_spec_context",
            "--spec",
            "002",
            "--specs-root",
            self.specs_root,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Parent body", result.stdout)
        self.assertIn("Child body", result.stdout)

    def test_gateway_query_uses_selected_root(self):
        result = self._run(
            "gateway.py",
            "query_specs",
            "--action",
            "next-number",
            "--specs-root",
            self.specs_root,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), {"next": "003"})

    def test_direct_status_update_uses_selected_root(self):
        result = subprocess.run(
            [
                sys.executable,
                "-c",
                (
                    "from specs.server import update_spec_status; "
                    "update_spec_status('002', 'in-progress', specs_root='.agents/specs')"
                ),
            ],
            cwd=self.project,
            env={**os.environ, "PYTHONPATH": str(MCP_ROOT)},
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("status: in-progress", self.feature.read_text(encoding="utf-8"))

    def test_gateway_load_reports_mismatch_on_stderr(self):
        mismatch = self.feature.rename(self.feature.with_name("005.story"))
        result = self._run(
            "gateway.py",
            "load_spec_context",
            "--spec",
            "002",
            "--specs-root",
            self.specs_root,
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn(str(mismatch.resolve()), result.stderr)
        self.assertIn("filename has '005'", result.stderr)
        self.assertIn("frontmatter has '002'", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_find_selects_external_root_for_only_the_calling_session_and_project(self):
        alternate = self._alternate_spec()
        self.assertEqual(self._permission(alternate), "ask")
        result = self._run(
            "../skills/find-spec/scripts/find-spec-query.py",
            "scan",
            "--specs-root",
            str(alternate.parent),
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self._permission(alternate), "allow")
        self.assertEqual(self._permission(self.epic), "ask")
        self.assertEqual(self._permission(alternate, session="another"), "ask")
        self.assertEqual(self._permission(alternate, project=self.temporary), "ask")
        self.assertEqual(self._permission(alternate, tool="Write"), "ask")
        self.assertEqual(self._permission(alternate, tool="Edit"), "ask")
        escaped = alternate.with_name(self.feature.name)
        escaped.symlink_to(self.feature)
        self.assertEqual(self._permission(escaped), "ask")
        incoming = self.project / alternate.name
        incoming.symlink_to(alternate)
        self.assertEqual(self._permission(incoming), "ask")
        self.assertEqual(
            self._permission(alternate.name, cwd=alternate.parent), "allow"
        )
        unrelated = alternate.with_name("notes.md")
        unrelated.write_text(alternate.read_text(encoding="utf-8"), encoding="utf-8")
        self.assertEqual(self._permission(unrelated), "ask")

    def test_build_selects_mixed_root_until_session_end(self):
        alternate = self._alternate_spec()
        legacy = alternate.with_name("Spec.md")
        legacy.write_text("---\nnumber: 003\n---\n", encoding="utf-8")
        self.assertEqual(self._permission(legacy), "ask")
        result = self._run(
            "../skills/build-spec/scripts/build-spec-query.py",
            "next-number",
            "--specs-root",
            str(alternate.parent),
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), {"next": "004"})
        self.assertEqual(self._permission(legacy), "allow")
        hooks = json.loads((MCP_ROOT.parent / "hooks" / "hooks.json").read_text())
        cleanup = hooks["hooks"]["SessionEnd"][0]["hooks"][0]
        result = self._run(
            cleanup["command"].split()[-1].removeprefix("mcp-server/"),
            request={
                "session_id": "selected-root-test",
                "hook_event_name": "SessionEnd",
            },
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self._permission(legacy), "ask")
        self.assertEqual(self._permission(self.epic), "allow")

    def test_reads_through_a_selected_directory_alias(self):
        spec = self._alternate_spec()
        folder = spec.parent / "001-epic"
        folder.mkdir()
        spec = spec.rename(folder / spec.name)
        alias = self.temporary / "directory-alias"
        alias.symlink_to(folder.parent, target_is_directory=True)

        result = self._run(
            "../skills/find-spec/scripts/find-spec-query.py",
            "scan",
            "--specs-root",
            str(alias),
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self._permission(spec), "allow")
        self.assertEqual(self._permission(alias / folder.name / spec.name), "allow")

        subtree_alias = self.temporary / "subtree-alias"
        subtree_alias.symlink_to(folder, target_is_directory=True)
        self.assertEqual(self._permission(subtree_alias / spec.name), "ask")

    def test_mcp_parse_and_query_each_select_root(self):
        alternate = self._alternate_spec()
        result = json.loads(
            self._mcp(
                "parse_spec", file_path=str(alternate), specs_root=str(alternate.parent)
            )
        )
        self.assertEqual(result["number"], "001")
        self.assertEqual(self._permission(alternate), "allow")
        self.assertEqual(self._permission(self.feature), "ask")
        result = json.loads(
            self._mcp("query_specs", action="scan", specs_root=self.specs_root)
        )
        self.assertEqual(len(result), 2)
        self.assertEqual(self._permission(alternate), "ask")
        self.assertEqual(self._permission(self.feature), "allow")

    def test_failed_query_keeps_previous_root(self):
        alternate = self._alternate_spec()
        json.loads(
            self._mcp("query_specs", action="scan", specs_root=str(alternate.parent))
        )
        self.feature.rename(self.feature.with_name("005.story"))
        self._mcp("query_specs", action="scan", specs_root=self.specs_root)
        self.assertEqual(self._permission(alternate), "allow")

    def _alternate_spec(self):
        alternate = self.temporary / "alternate" / self.epic.name
        alternate.parent.mkdir()
        alternate.write_text(self.epic.read_text(encoding="utf-8"), encoding="utf-8")
        return alternate

    def _add_nested_duplicate(self, nested):
        duplicate = nested / ".claude" / "specs" / "001-duplicate" / "Spec.md"
        duplicate.parent.mkdir(parents=True)
        duplicate.write_text(
            "---\nnumber: 001\nfeature: Wrong parent\n---\nWrong body\n",
            encoding="utf-8",
        )
        (self.project / ".git").touch()

    def _write_root_config(self, destination, root):
        destination.write_text(
            f"[specs]\nroot = {json.dumps(root)}\n", encoding="utf-8"
        )

    def _permission(
        self, spec, session="selected-root-test", project=None, tool="Read", cwd=None
    ):
        result = self._run(
            "hooks/allow_plugin_file_access.py",
            request={
                "session_id": session,
                "hook_event_name": "PermissionRequest",
                "cwd": str(cwd or self.project),
                "tool_name": tool,
                "tool_input": {"file_path": str(spec)},
            },
            project=project,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)["hookSpecificOutput"]["decision"]["behavior"]

    def _mcp(self, name, *, cwd=None, **arguments):
        result = self._rpc(
            "tools/call", {"name": name, "arguments": arguments}, cwd=cwd
        )
        return result["content"][0]["text"]

    def _rpc(self, method, params, *, cwd=None):
        result = self._run(
            "specs/server.py",
            request={
                "jsonrpc": "2.0",
                "id": 1,
                "method": method,
                "params": params,
            },
            cwd=cwd,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)["result"]

    def _run(self, module, *args, request=None, project=None, cwd=None):
        return subprocess.run(
            [sys.executable, str(MCP_ROOT / module), *args],
            cwd=cwd or self.project,
            env={
                **os.environ,
                "CLAUDE_CODE_SESSION_ID": "selected-root-test",
                "CLAUDE_PROJECT_DIR": str(project or self.project),
                "TMPDIR": str(self.temporary),
                "HOME": str(self.home),
            },
            input=json.dumps(request) + "\n" if request else "",
            capture_output=True,
            text=True,
            check=False,
        )
