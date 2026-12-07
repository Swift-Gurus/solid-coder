"""Tests for the `--base <ref>` option of prepare-changes.py (CLI contract)."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = (
    Path(__file__).resolve().parents[4]
    / "skills/prepare-review-input/scripts/prepare-changes.py"
)


class BaseRepo:
    """Temporary git repo with helpers to commit and run the script."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self.git("init")
        self.git("config", "user.email", "test@test.com")
        self.git("config", "user.name", "Test")
        self.write("Example.swift", "import Foundation\n\nclass Foo {}\n")
        self.commit("init")

    def git(self, *args: str) -> str:
        result = subprocess.run(
            ["git", "-c", "core.hooksPath=/dev/null", *args],
            cwd=self.path,
            capture_output=True,
            text=True,
            check=True,
        )
        return result.stdout.strip()

    def write(self, name: str, content: str) -> None:
        (self.path / name).write_text(content)

    def commit(self, message: str) -> None:
        self.git("add", ".")
        self.git("commit", "-m", message)

    def head(self) -> str:
        return self.git("rev-parse", "HEAD")

    def run(self, *extra: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(SCRIPT), *extra],
            cwd=self.path,
            capture_output=True,
            text=True,
            check=False,
        )

    def files_by_path(self, *extra: str) -> dict:
        result = self.run(*extra)
        assert result.returncode == 0, result.stderr
        data = json.loads(result.stdout)
        return {f["file_path"]: f for f in data["files"] or []}


@pytest.fixture
def repo(tmp_path) -> BaseRepo:
    return BaseRepo(tmp_path)


class TestPrepareChangesBase:
    def test_base_collects_commits_unstaged_and_untracked(self, repo):
        base = repo.head()
        repo.write("Committed.swift", "struct A {}\nstruct B {}\n")
        repo.commit("add committed")
        repo.write(
            "Example.swift", "import Foundation\n\nclass Foo {\n    var x = 1\n}\n"
        )
        repo.write("Untracked.swift", "let a = 1\nlet b = 2\nlet c = 3\n")

        files = repo.files_by_path("--base", base)

        assert files["Committed.swift"]["changed_ranges"] == [{"start": 1, "end": 2}]
        assert files["Example.swift"]["changed_ranges"] == [{"start": 3, "end": 5}]
        assert files["Untracked.swift"]["changed_ranges"] == [{"start": 1, "end": 3}]

    def test_without_base_ignores_committed_work(self, repo):
        repo.write("Committed.swift", "struct A {}\n")
        repo.commit("add committed")

        assert repo.files_by_path() == {}

    def test_base_at_head_with_clean_tree_has_no_files(self, repo):
        assert repo.files_by_path("--base", repo.head()) == {}

    def test_base_is_recorded_in_metadata(self, repo):
        base = repo.head()
        result = repo.run("--base", base)

        assert json.loads(result.stdout)["metadata"]["base_ref"] == base

    def write_marker(self, repo, name="marker", content=None) -> Path:
        folder = repo.path.parent / f"{repo.path.name}-{name}"
        folder.mkdir()
        (folder / "git-marker.json").write_text(
            content if content is not None else json.dumps({"commit": repo.head()})
        )
        return folder

    def test_since_reviews_only_committed_range_after_marker(self, repo):
        marker = self.write_marker(repo)
        repo.write("Committed.swift", "struct A {}\nstruct B {}\n")
        repo.commit("after marker")
        repo.write(
            "Example.swift", "import Foundation\n\nclass Foo {\n    var x = 1\n}\n"
        )
        repo.write("Untracked.swift", "let a = 1\n")

        result = repo.run("--since", str(marker))

        data = json.loads(result.stdout)
        assert result.returncode == 0, result.stderr
        assert [f["file_path"] for f in data["files"]] == ["Committed.swift"]
        assert data["files"][0]["changed_ranges"] == [{"start": 1, "end": 2}]
        assert data["metadata"]["since_marker"] == str(marker)
        assert (
            data["metadata"]["base_ref"]
            == json.loads((marker / "git-marker.json").read_text())["commit"]
        )

    def test_since_missing_marker_exits_2(self, repo):
        result = repo.run("--since", str(repo.path / "nowhere"))

        assert result.returncode == 2
        assert "git-marker.json" in result.stderr

    def test_since_corrupt_marker_exits_2(self, repo):
        marker = self.write_marker(repo, content="not json")

        assert repo.run("--since", str(marker)).returncode == 2

    def test_since_unresolvable_commit_exits_2(self, repo):
        marker = self.write_marker(repo, content=json.dumps({"commit": "deadbeef"}))

        result = repo.run("--since", str(marker))

        assert result.returncode == 2
        assert "deadbeef" in result.stderr

    def test_since_with_base_exits_2(self, repo):
        marker = self.write_marker(repo)

        result = repo.run("--since", str(marker), "--base", repo.head())

        assert result.returncode == 2
        assert "mutually exclusive" in result.stderr

    def test_invalid_base_fails_with_message(self, repo):
        result = repo.run("--base", "does-not-exist")

        assert result.returncode != 0
        assert "does-not-exist" in result.stderr
