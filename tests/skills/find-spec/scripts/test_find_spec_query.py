"""Unit tests for find-spec/scripts/find-spec-query.py"""

import json
import os
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

SCRIPT = os.path.join(
    str(Path(__file__).resolve().parents[4] / "skills/find-spec/scripts"),
    "find-spec-query.py",
)


def run(args: list, specs_root: str | None = None, *, cwd: Path | None = None) -> tuple:
    cmd = [sys.executable, SCRIPT] + args
    if specs_root:
        cmd += ["--specs-root", specs_root]
    caller = cwd if cwd is not None else specs_root
    result = subprocess.run(
        cmd, cwd=caller, capture_output=True, text=True, check=False
    )
    return result.returncode, result.stdout.strip(), result.stderr.strip()


def make_spec(
    folder: Path,
    number: str,
    feature: str,
    spec_type: str,
    status: str,
    parent: str = "",
    blocked_by: list | None = None,
    *,
    filename: str = "Spec.md",
) -> Path:
    """Create a spec as folder/Spec.md (new folder-per-spec convention)."""
    spec_folder = folder / f"{number}-{feature}"
    spec_folder.mkdir(parents=True, exist_ok=True)
    path = spec_folder / filename
    parent_line = f"parent: {parent}" if parent else ""
    blocked_lines = ""
    if blocked_by:
        blocked_lines = "blocked-by:\n" + "".join(f"  - {b}\n" for b in blocked_by)
    path.write_text(
        f"---\nnumber: {number}\nfeature: {feature}\ntype: {spec_type}\nstatus: {status}\n{parent_line}\n{blocked_lines}---\n\n# {feature}\n"
    )
    return path


class TestScanBasic(unittest.TestCase):
    def test_external_root_falls_back_to_caller_config_before_user_defaults(self):
        with TemporaryDirectory() as tmp:
            home = Path(tmp)
            caller = home / "caller"
            target = home / "target"
            user_config = home / ".config/solid-coder/config.toml"
            caller_config = caller / ".solid-coder/config.toml"
            target_config = target / ".solid-coder/config.toml"
            for config in (user_config, caller_config, target_config):
                config.parent.mkdir(parents=True)
            user_config.write_text('[specs]\nprefix = "USER"\n', encoding="utf-8")
            caller_config.write_text('[specs]\nprefix = "CALLER"\n', encoding="utf-8")
            target_config.write_text("[frontmatter]\n", encoding="utf-8")
            root = target / ".agents/specs"
            make_spec(
                root,
                "CALLER-004",
                "caller",
                "epic",
                "ready",
                filename="CALLER-004.spec",
            )
            make_spec(
                root,
                "TARGET-012",
                "target",
                "epic",
                "ready",
                filename="TARGET-012.spec",
            )

            with patch.dict(os.environ, {"HOME": str(home)}):
                code, out, err = run(["next-number"], str(root), cwd=caller)
                self.assertEqual(code, 0, err or out)
                self.assertEqual(json.loads(out), {"next": "CALLER-005"})
                alternate = home / ".solid-coder/config.toml"
                alternate.parent.mkdir()
                user_config.rename(alternate)
                target_config.unlink()
                code, out, err = run(["next-number"], str(root), cwd=caller)
                self.assertEqual(code, 0, err or out)
                self.assertEqual(json.loads(out), {"next": "CALLER-005"})
                target_config.write_text(
                    '[specs]\nprefix = "TARGET"\n', encoding="utf-8"
                )
                code, out, err = run(["next-number"], str(root), cwd=caller)
                self.assertEqual(code, 0, err or out)
                self.assertEqual(json.loads(out), {"next": "TARGET-013"})

    def test_empty_specs_table_activates_defaults_and_agents_root(self):
        with TemporaryDirectory() as tmp:
            project = Path(tmp)
            config = project / ".solid-coder/config.toml"
            config.parent.mkdir()
            config.write_text("[specs]\n", encoding="utf-8")
            root = project / ".agents/specs"
            make_spec(
                root, "SPEC-019", "epic", "epic", "ready", filename="SPEC-019.spec"
            )
            with patch.dict(os.environ, {"HOME": tmp}):
                code, out, err = run(["next-number"], str(root), cwd=project)
                self.assertEqual(code, 0, err or out)
                self.assertEqual(json.loads(out), {"next": "SPEC-020"})
                code, out, err = run(["ancestors", "SPEC-019"], cwd=project)
                self.assertEqual(code, 0, err or out)
                self.assertEqual(
                    [record["number"] for record in json.loads(out)], ["SPEC-019"]
                )
                legacy_root = project / ".claude/specs"
                make_spec(legacy_root, "SPEC-001", "legacy", "epic", "ready")
                code, out, err = run(["next-number"], cwd=project)
                self.assertEqual(code, 0, err or out)
                self.assertEqual(json.loads(out), {"next": "SPEC-002"})

    def test_scans_configured_specs_with_relative_root(self):
        with TemporaryDirectory() as tmp:
            project = Path(tmp)
            config = project / ".solid-coder" / "config.toml"
            config.parent.mkdir()
            config.write_text(
                '[specs]\nprefix = "req"\nextension = ".spec"\n', encoding="utf-8"
            )
            root = project / ".agents" / "specs"
            epic = make_spec(
                root, "req-001", "epic", "epic", "draft", filename="req-001.spec"
            )
            feature = make_spec(
                epic.parent / "features",
                "req-002",
                "feat",
                "feature",
                "ready",
                "req-001",
                filename="req-002.spec",
            )
            make_spec(
                feature.parent / "subtasks",
                "req-003",
                "task",
                "subtask",
                "ready",
                "req-002",
                filename="req-003.spec",
            )
            make_spec(
                feature.parent / "bugs",
                "req-004",
                "bug",
                "bug",
                "ready",
                "req-002",
                filename="req-004.spec",
            )

            for args, expected in (
                (["scan", "--status", "ready"], ["req-004", "req-002", "req-003"]),
                (["children", "req-002"], ["req-004", "req-003"]),
                (["ancestors", "req-003"], ["req-001", "req-002", "req-003"]),
            ):
                with self.subTest(args=args):
                    code, out, err = run(args, ".agents/specs", cwd=project)
                    self.assertEqual(code, 0, err or out)
                    self.assertEqual(
                        [entry["number"] for entry in json.loads(out)], expected
                    )

    def test_number_mismatch_reports_path_and_both_numbers(self):
        with TemporaryDirectory() as tmp:
            project = Path(tmp)
            config = project / ".solid-coder" / "config.toml"
            config.parent.mkdir()
            config.write_text('[specs]\nextension = ".spec"\n', encoding="utf-8")
            path = make_spec(
                project / ".agents/specs",
                "SPEC-006",
                "wrong",
                "epic",
                "draft",
                filename="SPEC-005.spec",
            )
            code, out, err = run(["next-number"], str(path.parents[1]))
            self.assertEqual(code, 1)
            message = json.loads(out)["message"]
            for value in (str(path.resolve()), "SPEC-005", "SPEC-006"):
                self.assertIn(value, message)
                self.assertIn(value, err)

    def test_returns_all_specs(self):
        with TemporaryDirectory() as tmp:
            make_spec(Path(tmp), "SPEC-001", "epic-a", "epic", "draft")
            make_spec(Path(tmp), "SPEC-002", "feat-a", "feature", "ready", "SPEC-001")
            code, out, _ = run(["scan"], tmp)
            self.assertEqual(code, 0)
            data = json.loads(out)
            self.assertEqual(len(data), 2)

    def test_filter_type(self):
        with TemporaryDirectory() as tmp:
            make_spec(Path(tmp), "SPEC-001", "epic-a", "epic", "draft")
            make_spec(Path(tmp), "SPEC-002", "feat-a", "feature", "draft", "SPEC-001")
            _code, out, _ = run(["scan", "--type", "epic"], tmp)
            data = json.loads(out)
            self.assertEqual(len(data), 1)
            self.assertEqual(data[0]["number"], "SPEC-001")

    def test_filter_status_single(self):
        with TemporaryDirectory() as tmp:
            make_spec(Path(tmp), "SPEC-001", "epic-a", "epic", "draft")
            make_spec(Path(tmp), "SPEC-002", "epic-b", "epic", "ready")
            _code, out, _ = run(["scan", "--status", "draft"], tmp)
            data = json.loads(out)
            self.assertEqual(len(data), 1)
            self.assertEqual(data[0]["status"], "draft")

    def test_filter_status_multiple(self):
        with TemporaryDirectory() as tmp:
            make_spec(Path(tmp), "SPEC-001", "epic-a", "epic", "draft")
            make_spec(Path(tmp), "SPEC-002", "epic-b", "epic", "ready")
            make_spec(Path(tmp), "SPEC-003", "epic-c", "epic", "done")
            _code, out, _ = run(["scan", "--status", "draft,ready"], tmp)
            data = json.loads(out)
            self.assertEqual(len(data), 2)

    def test_no_parent_filter(self):
        with TemporaryDirectory() as tmp:
            make_spec(Path(tmp), "SPEC-001", "root-epic", "epic", "draft")
            make_spec(
                Path(tmp), "SPEC-002", "child-feat", "feature", "draft", "SPEC-001"
            )
            _code, out, _ = run(["scan", "--no-parent"], tmp)
            data = json.loads(out)
            self.assertEqual(len(data), 1)
            self.assertEqual(data[0]["number"], "SPEC-001")

    def test_parent_filter(self):
        with TemporaryDirectory() as tmp:
            make_spec(Path(tmp), "SPEC-001", "root-epic", "epic", "draft")
            make_spec(Path(tmp), "SPEC-002", "feat-a", "feature", "draft", "SPEC-001")
            make_spec(Path(tmp), "SPEC-003", "feat-b", "feature", "ready", "SPEC-001")
            _code, out, _ = run(["scan", "--parent", "SPEC-001"], tmp)
            data = json.loads(out)
            self.assertEqual(len(data), 2)

    def test_empty_specs_root(self):
        with TemporaryDirectory() as tmp:
            code, out, _ = run(["scan"], tmp)
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(out), [])


class TestChildren(unittest.TestCase):
    def test_returns_direct_children(self):
        with TemporaryDirectory() as tmp:
            make_spec(Path(tmp), "SPEC-001", "epic-a", "epic", "draft")
            make_spec(Path(tmp), "SPEC-002", "feat-a", "feature", "draft", "SPEC-001")
            make_spec(Path(tmp), "SPEC-003", "feat-b", "feature", "draft", "SPEC-001")
            _code, out, _ = run(["children", "SPEC-001"], tmp)
            data = json.loads(out)
            self.assertEqual(len(data), 2)

    def test_not_found(self):
        with TemporaryDirectory() as tmp:
            code, out, _ = run(["children", "SPEC-999"], tmp)
            self.assertEqual(code, 1)
            self.assertIn("not_found", out)


class TestAncestors(unittest.TestCase):
    def test_chain_root_to_leaf(self):
        with TemporaryDirectory() as tmp:
            make_spec(Path(tmp), "SPEC-001", "root-epic", "epic", "draft")
            make_spec(
                Path(tmp), "SPEC-002", "child-feat", "feature", "draft", "SPEC-001"
            )
            _code, out, _ = run(["ancestors", "SPEC-002"], tmp)
            data = json.loads(out)
            self.assertEqual(data[0]["number"], "SPEC-001")
            self.assertEqual(data[1]["number"], "SPEC-002")

    def test_single_spec(self):
        with TemporaryDirectory() as tmp:
            make_spec(Path(tmp), "SPEC-001", "root-epic", "epic", "draft")
            _code, out, _ = run(["ancestors", "SPEC-001"], tmp)
            data = json.loads(out)
            self.assertEqual(len(data), 1)

    def test_not_found(self):
        with TemporaryDirectory() as tmp:
            code, _out, _ = run(["ancestors", "SPEC-999"], tmp)
            self.assertEqual(code, 1)

    def test_blocked_flag_merges_into_flat_array(self):
        with TemporaryDirectory() as tmp:
            make_spec(Path(tmp), "SPEC-001", "root-epic", "epic", "draft")
            make_spec(Path(tmp), "SPEC-002", "dep-feat", "feature", "done", "SPEC-001")
            make_spec(
                Path(tmp),
                "SPEC-003",
                "target-feat",
                "feature",
                "ready",
                "SPEC-001",
                blocked_by=["SPEC-002"],
            )
            code, out, _ = run(["ancestors", "SPEC-003", "--blocked"], tmp)
            self.assertEqual(code, 0)
            data = json.loads(out)
            self.assertIsInstance(data, list)
            numbers = [s["number"] for s in data]
            self.assertEqual(numbers, ["SPEC-001", "SPEC-003", "SPEC-002"])

    def test_blocked_flag_empty_blocked_by(self):
        with TemporaryDirectory() as tmp:
            make_spec(Path(tmp), "SPEC-001", "root-epic", "epic", "draft")
            make_spec(
                Path(tmp), "SPEC-002", "child-feat", "feature", "draft", "SPEC-001"
            )
            _code, out, _ = run(["ancestors", "SPEC-002", "--blocked"], tmp)
            data = json.loads(out)
            self.assertIsInstance(data, list)
            self.assertEqual(len(data), 2)  # just ancestors, no blocked-by

    def test_blocked_flag_missing_spec_skipped(self):
        with TemporaryDirectory() as tmp:
            make_spec(Path(tmp), "SPEC-001", "root-epic", "epic", "draft")
            make_spec(
                Path(tmp),
                "SPEC-002",
                "target",
                "feature",
                "draft",
                "SPEC-001",
                blocked_by=["SPEC-999"],
            )
            _code, out, _ = run(["ancestors", "SPEC-002", "--blocked"], tmp)
            data = json.loads(out)
            self.assertEqual(len(data), 2)  # SPEC-999 not found, skipped

    def test_blocked_flag_deduplicates(self):
        with TemporaryDirectory() as tmp:
            make_spec(Path(tmp), "SPEC-001", "root-epic", "epic", "draft")
            make_spec(
                Path(tmp),
                "SPEC-002",
                "child-feat",
                "feature",
                "draft",
                "SPEC-001",
                blocked_by=["SPEC-001"],
            )
            _code, out, _ = run(["ancestors", "SPEC-002", "--blocked"], tmp)
            data = json.loads(out)
            numbers = [s["number"] for s in data]
            self.assertEqual(
                numbers, ["SPEC-001", "SPEC-002"]
            )  # SPEC-001 not duplicated

    def test_without_blocked_flag_returns_flat_array(self):
        with TemporaryDirectory() as tmp:
            make_spec(Path(tmp), "SPEC-001", "root-epic", "epic", "draft")
            make_spec(
                Path(tmp),
                "SPEC-002",
                "child-feat",
                "feature",
                "draft",
                "SPEC-001",
                blocked_by=["SPEC-001"],
            )
            _code, out, _ = run(["ancestors", "SPEC-002"], tmp)
            data = json.loads(out)
            self.assertIsInstance(data, list)
            self.assertEqual(len(data), 2)  # blocked-by not included without flag


class TestNextNumber(unittest.TestCase):
    def test_uses_mixed_specs_and_unprefixed_configured_width(self):
        with TemporaryDirectory() as tmp:
            project = Path(tmp)
            config_dir = project / ".solid-coder"
            config_dir.mkdir()
            (config_dir / "config.toml").write_text(
                '[specs]\nprefix = "SPEC"\nextension = ".spec"\nnumber_width = 5\n',
                encoding="utf-8",
            )
            (config_dir / "config.local.toml").write_text(
                '[specs]\nprefix = ""\n', encoding="utf-8"
            )
            root = project / ".agents/specs"
            epic = make_spec(
                root, "00001", "epic", "epic", "draft", filename="00001.spec"
            )
            make_spec(
                epic.parent / "features",
                "00002",
                "child",
                "feature",
                "ready",
                "00001",
                filename="00002.spec",
            )
            make_spec(root, "SPEC-021", "legacy", "epic", "draft")
            make_spec(
                root,
                "SPEC-099",
                "unconfigured",
                "epic",
                "draft",
                filename="SPEC-099.spec",
            )

            code, out, err = run(["children", "00001"], str(root))
            self.assertEqual(code, 0, err or out)
            self.assertEqual([entry["number"] for entry in json.loads(out)], ["00002"])
            code, out, err = run(["next-number"], str(root))
            self.assertEqual(code, 0, err or out)
            self.assertEqual(json.loads(out), {"next": "00022"})

    def test_starts_at_001_when_empty(self):
        with TemporaryDirectory() as tmp:
            code, out, _ = run(["next-number"], tmp)
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(out)["next"], "SPEC-001")

    def test_increments_from_highest(self):
        with TemporaryDirectory() as tmp:
            make_spec(Path(tmp), "SPEC-001", "a", "epic", "draft")
            make_spec(Path(tmp), "SPEC-005", "b", "epic", "draft")
            _code, out, _ = run(["next-number"], tmp)
            self.assertEqual(json.loads(out)["next"], "SPEC-006")

    def test_zero_padded(self):
        with TemporaryDirectory() as tmp:
            make_spec(Path(tmp), "SPEC-009", "a", "epic", "draft")
            _code, out, _ = run(["next-number"], tmp)
            self.assertEqual(json.loads(out)["next"], "SPEC-010")


if __name__ == "__main__":
    unittest.main()
