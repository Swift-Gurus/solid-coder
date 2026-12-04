"""Recognizes explicit Python source destinations of shell write commands."""

import re
from collections.abc import Callable
from typing import Protocol

from hooks.shell_write.shell_command import ShellCommand

IN_PLACE_OPTION = re.compile(r"-(?:[A-Za-z]*i.*|-in-place(?:=.*)?)")

"""
solid-name: ShellWriteChecking
solid-category: abstraction
solid-description: Contract for recognizing protected source-file changes in an individual shell command.
"""


class ShellWriteChecking(Protocol):
    def check(self, command: ShellCommand) -> str | None: ...


"""
solid-name: PythonFileWritePolicy
solid-category: service
solid-description: Identifies shell redirects and file-manipulation commands targeting Python source paths.
"""


class PythonFileWritePolicy:
    def __init__(self, is_in_place: Callable[[str], bool]) -> None:
        self._is_in_place = is_in_place

    def check(self, command: ShellCommand) -> str | None:
        if self._includes_python_source(command.output_paths):
            return "Python source output redirect"
        if self._includes_python_source(self._file_operands(command)):
            return f"{command.executable} write to Python source"
        return None

    def _includes_python_source(self, paths: list[str]) -> bool:
        return any(path.lower().endswith(".py") for path in paths)

    def _file_operands(self, command: ShellCommand) -> list[str]:
        operands = command.arguments[1:]
        match command.executable:
            case "cp" | "mv":
                return operands[-1:] if len(operands) >= 2 else []
            case "touch":
                options_with_value = {"-r", "--reference", "-d", "--date", "-t"}
                return [
                    operand
                    for index, operand in enumerate(operands)
                    if not operand.startswith("-")
                    and (index == 0 or operands[index - 1] not in options_with_value)
                ]
            case "tee":
                return operands
            case "sed" | "perl" if any(self._is_in_place(arg) for arg in operands):
                return operands
            case _:
                return []
