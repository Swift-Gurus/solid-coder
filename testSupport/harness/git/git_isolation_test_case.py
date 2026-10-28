"""Creates independent parent repositories for Git isolation regression tests."""

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

"""
solid-name: GitIsolationTestCase
solid-category: unit-test
solid-description: Provides disposable parent repositories and verifies their Git metadata remains unchanged.
"""


class GitIsolationTestCase(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="git-fixture-isolation-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.repository = self.root / "repository"
        self.repository.mkdir()
        self.environment = {
            key: value
            for key, value in os.environ.items()
            if not key.startswith("GIT_")
        }
        self.environment.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        (self.repository / "original.txt").write_text("original\n", encoding="utf-8")
        for arguments in (
            ["init"],
            ["config", "core.hooksPath", os.devnull],
            ["config", "user.name", "Original"],
            ["config", "user.email", "original@example.invalid"],
            ["add", "original.txt"],
            ["commit", "-m", "original commit"],
        ):
            subprocess.run(
                ["git", *arguments],
                cwd=self.repository,
                env=self.environment,
                check=True,
                capture_output=True,
            )
        git_root = self.repository / ".git"
        self.original_metadata = {
            path: path.read_bytes()
            for path in (
                git_root / "config",
                git_root / "index",
                git_root / "HEAD",
                *git_root.joinpath("refs").rglob("*"),
            )
            if path.is_file()
        }
        self.fixture_root = self.root / "fixture"
        self.fixture_root.mkdir()

    def assertRepositoryUnchanged(self) -> None:
        for path, content in self.original_metadata.items():
            self.assertEqual(path.read_bytes(), content, str(path))
