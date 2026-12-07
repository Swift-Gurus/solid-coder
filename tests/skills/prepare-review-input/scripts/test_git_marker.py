"""Tests for git-marker.py (CLI contract)."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = (
    Path(__file__).resolve().parents[4]
    / "skills/prepare-review-input/scripts/git-marker.py"
)


class MarkerRepo:
    """Temp directory that may be turned into a git repo with one commit."""

    def __init__(self, path: Path) -> None:
        self.path = path

    def git(self, *args: str) -> str:
        result = subprocess.run(
            ["git", "-c", "core.hooksPath=/dev/null", *args],
            cwd=self.path,
            capture_output=True,
            text=True,
            check=True,
        )
        return result.stdout.strip()

    def init_with_commit(self) -> str:
        self.git("init")
        self.git("config", "user.email", "test@test.com")
        self.git("config", "user.name", "Test")
        (self.path / "A.swift").write_text("struct A {}\n")
        self.git("add", ".")
        self.git("commit", "-m", "init")
        return self.git("rev-parse", "HEAD")

    def save(self, target: Path) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(SCRIPT), "save", str(target)],
            cwd=self.path,
            capture_output=True,
            text=True,
            check=False,
        )


@pytest.fixture
def repo(tmp_path) -> MarkerRepo:
    work = tmp_path / "work"
    work.mkdir()
    return MarkerRepo(work)


class TestGitMarker:
    def test_save_writes_head_sha(self, repo, tmp_path):
        head = repo.init_with_commit()
        target = tmp_path / "out"

        result = repo.save(target)

        assert result.returncode == 0, result.stderr
        assert json.loads((target / "git-marker.json").read_text()) == {"commit": head}

    def test_save_creates_nested_directory(self, repo, tmp_path):
        repo.init_with_commit()
        target = tmp_path / "a" / "b" / "c"

        assert repo.save(target).returncode == 0
        assert (target / "git-marker.json").is_file()

    def test_outside_git_writes_nothing(self, repo, tmp_path):
        target = tmp_path / "out"

        result = repo.save(target)

        assert result.returncode == 0
        assert not (target / "git-marker.json").exists()
