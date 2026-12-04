"""Runs an external command; the single subprocess boundary."""

from collections.abc import Sequence
from pathlib import Path
from typing import Protocol

from eval_prepare.command_result import CommandResult


class CommandRunning(Protocol):
    def run(
        self,
        arguments: Sequence[str],
        working_directory: Path | None = None,
        standard_input: str | None = None,
        timeout: float | None = None,
    ) -> CommandResult: ...
