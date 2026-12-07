"""Detects git commands that skip git hooks."""

from collections.abc import Callable

from hooks.git_hook_gate.shell_segment_checking import ShellSegmentChecking
from hooks.shell_write.python_shell_write_gate import CommandChecking
from hooks.shell_write.shell_command_scanner import ShellCommandScanning

"""
solid-name: GitHookBypassGate
solid-category: service
solid-description: Scans every segment of a shell line with the segment checks and reports the first reason hooks are skipped, falling back to substring checks when the line cannot be tokenised.
"""


class GitHookBypassGate:
    def __init__(
        self,
        scanner: ShellCommandScanning,
        checks: tuple[ShellSegmentChecking, ...],
        is_tokenisable: Callable[[str], bool],
        fallback: CommandChecking,
    ) -> None:
        self._scanner = scanner
        self._checks = checks
        self._is_tokenisable = is_tokenisable
        self._fallback = fallback

    def check(self, command: str) -> str | None:
        if not self._is_tokenisable(command):
            return self._fallback.check(command)
        for segment in self._scanner.scan(command):
            for check in self._checks:
                if reason := check.check(segment):
                    return reason
        return None
