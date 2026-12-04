"""Runs commands through subprocess."""

import subprocess
from collections.abc import Sequence
from pathlib import Path

from eval_prepare.command_result import CommandResult
from eval_prepare.command_running import CommandRunning
from eval_prepare.prepare_error import PrepareError


class SubprocessCommandRunner(CommandRunning):
    def run(
        self,
        arguments: Sequence[str],
        working_directory: Path | None = None,
        standard_input: str | None = None,
        timeout: float | None = None,
    ) -> CommandResult:
        try:
            completed = subprocess.run(
                list(arguments),
                cwd=working_directory,
                input=standard_input,
                capture_output=True,
                text=True,
                timeout=timeout,
                check=False,
            )
        except (OSError, subprocess.TimeoutExpired) as error:
            raise PrepareError(f"{arguments[0]} failed to run: {error}") from error
        return CommandResult(completed.returncode, completed.stdout, completed.stderr)
