"""Runs Git commands for disposable repositories."""

import os
import subprocess
from pathlib import Path

"""
solid-name: GitCommandRunner
solid-category: unit-test
solid-description: Executes fixture Git commands with isolated repository configuration and transient test identity.
"""


class GitCommandRunner:
    def __init__(self, project_root: Path) -> None:
        self.project_root = project_root.resolve()

    def run(
        self, *arguments: str, check: bool = True
    ) -> subprocess.CompletedProcess[str]:
        # Hooks export Git paths that override cwd, including shared worktree metadata.
        environment = {
            key: value
            for key, value in os.environ.items()
            if not key.startswith("GIT_")
        }
        environment.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        result = subprocess.run(
            [
                "git",
                "-c",
                f"core.hooksPath={os.devnull}",
                "-c",
                "user.name=Test",
                "-c",
                "user.email=test@example.com",
                *arguments,
            ],
            check=False,
            cwd=self.project_root,
            env=environment,
            capture_output=True,
            text=True,
        )
        if check and result.returncode != 0:
            raise AssertionError(result.stderr)
        return result
