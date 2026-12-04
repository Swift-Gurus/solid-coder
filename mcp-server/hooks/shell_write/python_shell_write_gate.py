"""Adds explicit Python source write detection to a legacy command checker."""

from typing import Protocol

from hooks.shell_write.python_file_write_policy import ShellWriteChecking
from hooks.shell_write.shell_command_scanner import ShellCommandScanning

"""
solid-name: CommandChecking
solid-category: abstraction
solid-description: Contract for identifying a shell command that violates a hook rule.
"""


class CommandChecking(Protocol):
    def check(self, command: str) -> str | None: ...


"""
solid-name: PythonShellWriteGate
solid-category: service
solid-description: Applies Python source write policies to shell commands while retaining legacy protection.
"""


class PythonShellWriteGate:
    def __init__(
        self,
        wrapped: CommandChecking,
        scanner: ShellCommandScanning,
        policies: tuple[ShellWriteChecking, ...],
    ) -> None:
        self._wrapped = wrapped
        self._scanner = scanner
        self._policies = policies

    def check(self, command: str) -> str | None:
        legacy_result = self._wrapped.check(command)
        if legacy_result or ".py" not in command.lower():
            return legacy_result
        results = (
            policy.check(parsed)
            for parsed in self._scanner.scan(command)
            for policy in self._policies
        )
        return next((result for result in results if result is not None), None)
