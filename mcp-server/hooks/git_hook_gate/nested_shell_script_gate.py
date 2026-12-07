"""Extends a command check into nested shell scripts."""

from hooks.git_hook_gate.shell_script_reading import ShellScriptReading
from hooks.shell_write.python_shell_write_gate import CommandChecking
from hooks.shell_write.shell_command_scanner import ShellCommandScanning

"""
solid-name: NestedShellScriptGate
solid-category: decorator
solid-description: Decorates a command check so scripts passed to sh -c, bash -lc, or eval are checked too, up to a depth limit.
"""


class NestedShellScriptGate:
    def __init__(
        self,
        wrapped: CommandChecking,
        scanner: ShellCommandScanning,
        reader: ShellScriptReading,
        max_depth: int,
    ) -> None:
        self._wrapped = wrapped
        self._scanner = scanner
        self._reader = reader
        self._max_depth = max_depth

    def check(self, command: str) -> str | None:
        return self._check(command, 0)

    def _check(self, command: str, depth: int) -> str | None:
        if reason := self._wrapped.check(command):
            return reason
        if depth >= self._max_depth:
            return None
        try:
            segments = list(self._scanner.scan(command))
        except (ValueError, IndexError):
            return None
        for segment in segments:
            script = self._reader.read(segment)
            if script and (reason := self._check(script, depth + 1)):
                return reason
        return None
