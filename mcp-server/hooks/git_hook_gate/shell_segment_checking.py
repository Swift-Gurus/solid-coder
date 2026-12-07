"""Defines one rule applied to each shell command segment."""

from typing import Protocol

from hooks.shell_write.shell_command import ShellCommand

"""
solid-name: ShellSegmentChecking
solid-category: abstraction
solid-description: Contract for a rule that returns the reason a scanned shell command segment skips git hooks, or None.
"""


class ShellSegmentChecking(Protocol):
    def check(self, segment: ShellCommand) -> str | None: ...
