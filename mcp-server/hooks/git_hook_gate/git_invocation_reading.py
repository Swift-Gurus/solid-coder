"""Defines reading of git invocations from shell commands."""

from typing import Protocol

from hooks.git_hook_gate.git_invocation import GitInvocation
from hooks.shell_write.shell_command import ShellCommand

"""
solid-name: GitInvocationReading
solid-category: abstraction
solid-description: Contract for extracting a git invocation from a scanned shell command when it is one.
"""


class GitInvocationReading(Protocol):
    def read(self, command: ShellCommand) -> GitInvocation | None: ...
