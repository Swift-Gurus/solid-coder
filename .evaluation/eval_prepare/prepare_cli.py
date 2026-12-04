"""Runs the prepare command: argument handling, preparation and exit codes."""

from collections.abc import Sequence
from pathlib import Path
from typing import TextIO

from eval_prepare.command_running import CommandRunning
from eval_prepare.prepare_error import PrepareError
from eval_prepare.skill_preparer_factory import SkillPreparerFactory

"""
solid-name: PrepareCli
solid-category: service
solid-description: Turns command line arguments into a skill preparation and reports the outcome as an exit code.
"""


class PrepareCli:
    def __init__(
        self,
        runner: CommandRunning,
        factory: SkillPreparerFactory,
        output: TextIO,
        errors: TextIO,
    ) -> None:
        self._runner = runner
        self._factory = factory
        self._output = output
        self._errors = errors

    def run(self, arguments: Sequence[str]) -> int:
        if len(arguments) != 2:
            self._errors.write("usage: prepare.py <skill path> <copy dir>\n")
            return 2
        skill, copy = arguments
        try:
            repository = self._repository()
            if self._factory.make(repository, Path(copy)).prepare():
                self._output.write(f"skills:eval:prepare: {skill}: prepared runtime\n")
        except PrepareError as error:
            self._errors.write(f"skills:eval:prepare: {skill}: {error}\n")
            return 1
        return 0

    def _repository(self) -> Path:
        result = self._runner.run(["git", "rev-parse", "--show-toplevel"])
        if result.returncode != 0:
            raise PrepareError(f"not inside a Git repository: {result.stderr.strip()}")
        return Path(result.stdout.strip())
