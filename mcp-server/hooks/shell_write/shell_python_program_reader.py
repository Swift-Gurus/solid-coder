"""Locates programs passed directly to the Python interpreter by a shell command."""

import re
from collections.abc import Callable
from typing import Protocol

from hooks.shell_write.shell_command import ShellCommand

PYTHON_INTERPRETER = re.compile(r"python(?:[23](?:\.\d+)?)?")

"""
solid-name: ShellPythonProgramReading
solid-category: abstraction
solid-description: Contract for obtaining inline Python source from an individual shell command.
"""


class ShellPythonProgramReading(Protocol):
    def read(self, command: ShellCommand) -> str | None: ...


"""
solid-name: ShellPythonProgramReader
solid-category: utility
solid-description: Identifies Python interpreter invocations and extracts programs passed on the command line or standard input.
"""


class ShellPythonProgramReader:
    def __init__(self, is_python: Callable[[str], bool]) -> None:
        self._is_python = is_python

    def read(self, command: ShellCommand) -> str | None:
        if not self._is_python(command.executable):
            return None
        arguments = command.arguments
        for index, arg in enumerate(arguments[1:], start=1):
            if arg == "-":
                return command.heredoc
            if arg == "-c":
                return arguments[index + 1] if index + 1 < len(arguments) else None
            if arg in {"--", "-m"} or not arg.startswith("-"):
                return None
        return command.heredoc
