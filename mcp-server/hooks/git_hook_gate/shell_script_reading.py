"""Defines reading of nested shell scripts."""

from typing import Protocol

from hooks.shell_write.shell_command import ShellCommand

"""
solid-name: ShellScriptReading
solid-category: abstraction
solid-description: Contract for extracting the inner script text from a shell invocation segment, if it runs one.
"""


class ShellScriptReading(Protocol):
    def read(self, segment: ShellCommand) -> str | None: ...
