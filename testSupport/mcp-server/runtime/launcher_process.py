"""
solid-name: LauncherProcess
solid-category: unit-test
solid-description: Executes the launcher in a subprocess and returns the captured result.
"""

import subprocess
from pathlib import Path


class LauncherProcess:
    """Runs a launcher script through sh with a given environment."""

    def __init__(self, launcher: Path) -> None:
        self._launcher = launcher

    def run(
        self,
        arguments: list[str],
        env: dict[str, str],
        cwd: Path,
        stdin: str = "",
    ) -> "subprocess.CompletedProcess[str]":
        return subprocess.run(
            ["sh", str(self._launcher), *arguments],
            env=env,
            cwd=cwd,
            input=stdin,
            capture_output=True,
            text=True,
            timeout=300,
            check=False,
        )
