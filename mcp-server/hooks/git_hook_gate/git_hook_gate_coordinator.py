"""Coordinates the git hook bypass check and its permission decision."""

from hooks.shell_write.python_shell_write_gate import CommandChecking
from hooks.support.hook_utils import GateHandling
from hooks.support.shell_command_fields import ShellCommandFields

"""
solid-name: GitHookGateCoordinator
solid-category: service
solid-description: Checks shell commands for git hook bypasses and allows or blocks the tool call.
"""


class GitHookGateCoordinator:
    def __init__(
        self,
        fields: ShellCommandFields,
        checker: CommandChecking,
        gate: GateHandling,
    ) -> None:
        self._fields = fields
        self._checker = checker
        self._gate = gate

    def run(self, tool_name: str, tool_input: dict) -> None:
        command = self._fields.command(tool_name, tool_input)
        if not self._fields.supports(tool_name) or not command:
            self._gate.allow()
            return
        if reason := self._checker.check(command):
            self._gate.block(
                f"[git-hook-gate] Skipping git hooks is not allowed: {reason}. "
                "Fix the failures the hook reports and commit again."
            )
        else:
            self._gate.allow()
