"""Unit tests for build-spec/scripts/build-spec-query.py"""

import json
import os
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

SCRIPT = os.path.join(
    str(Path(__file__).resolve().parents[4] / "skills/build-spec/scripts"),
    "build-spec-query.py",
)


def run(args: list, specs_root: str | None = None) -> tuple:
    cmd = [sys.executable, SCRIPT] + args
    if specs_root:
        cmd += ["--specs-root", specs_root]
    result = subprocess.run(
        cmd, cwd=specs_root, capture_output=True, text=True, check=False
    )
    return result.returncode, result.stdout.strip(), result.stderr.strip()


def make_spec(
    folder: Path,
    number: str,
    feature: str,
    spec_type: str,
    status: str,
    parent: str = "",
    *,
    filename: str = "Spec.md",
) -> Path:
    """Create a spec as folder/Spec.md (new folder-per-spec convention)."""
    spec_folder = folder / f"{number}-{feature}"
    spec_folder.mkdir(parents=True, exist_ok=True)
    path = spec_folder / filename
    parent_line = f"parent: {parent}" if parent else ""
    path.write_text(
        f"---\nnumber: {number}\nfeature: {feature}\ntype: {spec_type}\nstatus: {status}\n{parent_line}\n---\n\n# {feature}\n"
    )
    return path


class TestTypes(unittest.TestCase):
    def test_returns_four_types(self):
        code, out, _ = run(["types"])
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertIn("epic", data)
        self.assertIn("feature", data)
        self.assertIn("bug", data)
        self.assertIn("subtask", data)
        self.assertEqual(len(data), 4)


class TestStatuses(unittest.TestCase):
    def test_returns_four_statuses(self):
        code, out, _ = run(["statuses"])
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertIn("draft", data)
        self.assertIn("ready", data)
        self.assertIn("in-progress", data)
        self.assertIn("done", data)
        self.assertEqual(len(data), 4)


class TestResolvePath(unittest.TestCase):
    def test_resolves_configured_filename_and_parent(self):
        with TemporaryDirectory() as tmp:
            project = Path(tmp)
            config = project / ".solid-coder" / "config.toml"
            config.parent.mkdir()
            config.write_text(
                '[specs]\nprefix = "REQ"\nextension = ".spec"\nnumber_width = 4\n',
                encoding="utf-8",
            )
            root = project / ".agents/specs"
            parent = make_spec(
                root, "REQ-0021", "epic", "epic", "draft", filename="REQ-0021.spec"
            )
            code, out, err = run(
                [
                    "resolve-path",
                    "feature",
                    "REQ-0022",
                    "child",
                    "--parent",
                    "REQ-0021",
                ],
                str(root),
            )
            self.assertEqual(code, 0, err or out)
            self.assertEqual(
                Path(json.loads(out)["path"]),
                parent.resolve().parent / "features/REQ-0022-child/REQ-0022.spec",
            )

            code, out, err = run(["next-number"], str(root))
            self.assertEqual(code, 0, err or out)
            self.assertEqual(json.loads(out), {"next": "REQ-0022"})

            code, out, _ = run(
                ["resolve-path", "epic", "REQ-22", "unpadded"], str(root)
            )
            self.assertEqual(code, 1)
            self.assertIn("REQ-22", json.loads(out)["message"])

    def test_root_epic(self):
        with TemporaryDirectory() as tmp:
            code, out, _ = run(["resolve-path", "epic", "SPEC-001", "my-epic"], tmp)
            self.assertEqual(code, 0)
            path = json.loads(out)["path"]
            self.assertTrue(path.endswith("SPEC-001-my-epic/Spec.md"))

    def test_feature_under_epic(self):
        with TemporaryDirectory() as tmp:
            make_spec(Path(tmp), "SPEC-001", "my-epic", "epic", "draft")
            code, out, _ = run(
                [
                    "resolve-path",
                    "feature",
                    "SPEC-002",
                    "my-feature",
                    "--parent",
                    "SPEC-001",
                ],
                tmp,
            )
            self.assertEqual(code, 0)
            path = json.loads(out)["path"]
            self.assertTrue(path.endswith("features/SPEC-002-my-feature/Spec.md"))

    def test_subtask_under_feature(self):
        """Subtask under feature parent → parent/subtasks/ (no features/ prefix)."""
        with TemporaryDirectory() as tmp:
            epic_dir = Path(tmp)
            make_spec(epic_dir, "SPEC-001", "epic", "epic", "draft")
            feat_dir = epic_dir / "SPEC-001-epic" / "features"
            make_spec(
                feat_dir, "SPEC-002", "my-feature", "feature", "draft", "SPEC-001"
            )
            code, out, _ = run(
                [
                    "resolve-path",
                    "subtask",
                    "SPEC-003",
                    "my-subtask",
                    "--parent",
                    "SPEC-002",
                ],
                tmp,
            )
            self.assertEqual(code, 0)
            path = json.loads(out)["path"]
            self.assertIn(
                "SPEC-002-my-feature/subtasks/SPEC-003-my-subtask/Spec.md", path
            )
            self.assertNotIn("features/subtasks", path.split("SPEC-002-my-feature/")[1])

    def test_subtask_under_epic(self):
        """Subtask under epic parent → parent/features/subtasks/."""
        with TemporaryDirectory() as tmp:
            make_spec(Path(tmp), "SPEC-001", "my-epic", "epic", "draft")
            code, out, _ = run(
                [
                    "resolve-path",
                    "subtask",
                    "SPEC-002",
                    "my-subtask",
                    "--parent",
                    "SPEC-001",
                ],
                tmp,
            )
            self.assertEqual(code, 0)
            path = json.loads(out)["path"]
            self.assertIn("features/subtasks/SPEC-002-my-subtask/Spec.md", path)

    def test_bug_under_feature(self):
        """Bug under feature parent → parent/bugs/ (no features/ prefix)."""
        with TemporaryDirectory() as tmp:
            epic_dir = Path(tmp)
            make_spec(epic_dir, "SPEC-001", "epic", "epic", "draft")
            feat_dir = epic_dir / "SPEC-001-epic" / "features"
            make_spec(
                feat_dir, "SPEC-002", "my-feature", "feature", "draft", "SPEC-001"
            )
            code, out, _ = run(
                ["resolve-path", "bug", "SPEC-003", "my-bug", "--parent", "SPEC-002"],
                tmp,
            )
            self.assertEqual(code, 0)
            path = json.loads(out)["path"]
            self.assertIn("SPEC-002-my-feature/bugs/SPEC-003-my-bug/Spec.md", path)
            self.assertNotIn("features/bugs", path.split("SPEC-002-my-feature/")[1])

    def test_bug_under_epic(self):
        """Bug under epic parent → parent/features/bugs/."""
        with TemporaryDirectory() as tmp:
            make_spec(Path(tmp), "SPEC-001", "my-epic", "epic", "draft")
            code, out, _ = run(
                ["resolve-path", "bug", "SPEC-002", "my-bug", "--parent", "SPEC-001"],
                tmp,
            )
            self.assertEqual(code, 0)
            path = json.loads(out)["path"]
            self.assertIn("features/bugs/SPEC-002-my-bug/Spec.md", path)

    def test_missing_parent_for_feature(self):
        with TemporaryDirectory() as tmp:
            code, out, _ = run(
                ["resolve-path", "feature", "SPEC-002", "my-feature"], tmp
            )
            self.assertEqual(code, 1)
            self.assertIn("missing_parent", out)

    def test_invalid_type(self):
        with TemporaryDirectory() as tmp:
            code, out, _ = run(["resolve-path", "unknown", "SPEC-001", "slug"], tmp)
            self.assertEqual(code, 1)
            self.assertIn("invalid_type", out)


class TestUpdateStatus(unittest.TestCase):
    def test_updates_numbered_child_and_legacy_parent(self):
        with TemporaryDirectory() as tmp:
            project = Path(tmp)
            config = project / ".solid-coder" / "config.toml"
            config.parent.mkdir()
            config.write_text('[specs]\nextension = ".spec"\n', encoding="utf-8")
            root = project / ".agents/specs"
            parent = make_spec(root, "SPEC-001", "epic", "epic", "draft")
            child = make_spec(
                parent.parent / "features",
                "SPEC-019",
                "child",
                "feature",
                "draft",
                "SPEC-001",
                filename="SPEC-019.spec",
            )
            code, out, err = run(["update-status", "SPEC-019", "ready"], str(root))
            self.assertEqual(code, 0, err or out)
            self.assertEqual(
                json.loads(out)["modified"],
                [str(child.resolve()), str(parent.resolve())],
            )
            self.assertIn("status: ready", child.read_text())
            self.assertIn("status: ready", parent.read_text())

    def test_updates_status_field(self):
        with TemporaryDirectory() as tmp:
            spec_path = make_spec(Path(tmp), "SPEC-001", "my-epic", "epic", "draft")
            code, _out, _ = run(["update-status", "SPEC-001", "ready"], tmp)
            self.assertEqual(code, 0)
            content = spec_path.read_text()
            self.assertIn("status: ready", content)

    def test_returns_modified_list(self):
        with TemporaryDirectory() as tmp:
            make_spec(Path(tmp), "SPEC-001", "my-epic", "epic", "draft")
            _code, out, _ = run(["update-status", "SPEC-001", "ready"], tmp)
            data = json.loads(out)
            self.assertIn("modified", data)
            self.assertEqual(len(data["modified"]), 1)

    def test_invalid_status(self):
        with TemporaryDirectory() as tmp:
            make_spec(Path(tmp), "SPEC-001", "my-epic", "epic", "draft")
            code, out, _ = run(["update-status", "SPEC-001", "invalid"], tmp)
            self.assertEqual(code, 1)
            self.assertIn("invalid_status", out)

    def test_not_found(self):
        with TemporaryDirectory() as tmp:
            code, out, _ = run(["update-status", "SPEC-999", "ready"], tmp)
            self.assertEqual(code, 1)
            self.assertIn("not_found", out)

    def test_blocked_by_draft_children(self):
        with TemporaryDirectory() as tmp:
            make_spec(Path(tmp), "SPEC-001", "my-epic", "epic", "draft")
            make_spec(Path(tmp), "SPEC-002", "my-feat", "feature", "draft", "SPEC-001")
            code, out, _ = run(["update-status", "SPEC-001", "ready"], tmp)
            self.assertEqual(code, 1)
            self.assertIn("blocked_by_draft_children", out)

    def test_propagates_ready_to_parent(self):
        with TemporaryDirectory() as tmp:
            parent_path = make_spec(Path(tmp), "SPEC-001", "root-epic", "epic", "draft")
            make_spec(Path(tmp), "SPEC-002", "feat-a", "feature", "ready", "SPEC-001")
            make_spec(Path(tmp), "SPEC-003", "feat-b", "feature", "draft", "SPEC-001")
            run(["update-status", "SPEC-003", "ready"], tmp)
            content = parent_path.read_text()
            self.assertIn("status: ready", content)

    def test_propagates_done_to_parent(self):
        with TemporaryDirectory() as tmp:
            parent_path = make_spec(Path(tmp), "SPEC-001", "root-epic", "epic", "ready")
            make_spec(Path(tmp), "SPEC-002", "feat-a", "feature", "done", "SPEC-001")
            make_spec(Path(tmp), "SPEC-003", "feat-b", "feature", "ready", "SPEC-001")
            run(["update-status", "SPEC-003", "done"], tmp)
            content = parent_path.read_text()
            self.assertIn("status: done", content)


if __name__ == "__main__":
    unittest.main()
