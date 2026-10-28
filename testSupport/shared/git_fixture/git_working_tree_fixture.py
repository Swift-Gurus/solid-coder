"""Initializes disposable Git repositories for tests."""

from __future__ import annotations

from pathlib import Path

from .git_command_runner import GitCommandRunner

"""
solid-name: GitWorkingTreeFixture
solid-category: unit-test
solid-description: Initializes disposable Git repositories and verifies their working-tree boundaries.
"""


class GitWorkingTreeFixture:
    def __init__(self, project_root: Path) -> None:
        self.project_root = project_root.resolve()
        self.commands = GitCommandRunner(self.project_root)

    def initialize(self) -> None:
        git_directory = self.project_root / ".git"
        ownership_marker = git_directory / "solid-coder-fixture"
        already_initialized = git_directory.exists() or git_directory.is_symlink()
        if already_initialized:
            if (
                git_directory.is_symlink()
                or not ownership_marker.is_file()
                or ownership_marker.read_text(encoding="utf-8")
                != str(self.project_root)
            ):
                raise AssertionError(
                    f"Refusing to initialize an existing checkout: {self.project_root}"
                )
        else:
            existing = self.commands.run("rev-parse", "--absolute-git-dir", check=False)
            if (
                existing.returncode == 0
                and Path(existing.stdout.strip()).resolve() == self.project_root
            ):
                raise AssertionError(
                    f"Refusing to initialize an existing bare repository: {self.project_root}"
                )
            self.commands.run("init")
        actual_directory = Path(
            self.commands.run("rev-parse", "--absolute-git-dir").stdout.strip()
        ).resolve()
        if actual_directory != git_directory:
            raise AssertionError(
                f"Fixture Git directory escaped its root: {actual_directory}"
            )
        if not already_initialized:
            ownership_marker.write_text(str(self.project_root), encoding="utf-8")
