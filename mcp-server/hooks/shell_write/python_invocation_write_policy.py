"""Recognizes writes from programs passed directly to the Python interpreter."""

from hooks.shell_write.python_source_write_detector import PythonWriteDetecting
from hooks.shell_write.shell_command import ShellCommand
from hooks.shell_write.shell_python_program_reader import ShellPythonProgramReading

"""
solid-name: PythonInvocationWritePolicy
solid-category: service
solid-description: Identifies writes to Python source files by programs passed directly to the interpreter.
"""


class PythonInvocationWritePolicy:
    def __init__(
        self, reader: ShellPythonProgramReading, detector: PythonWriteDetecting
    ) -> None:
        self._reader = reader
        self._detector = detector

    def check(self, command: ShellCommand) -> str | None:
        program = self._reader.read(command)
        if program and self._detector.writes_source(program):
            return "Python program writes to source"
        return None
