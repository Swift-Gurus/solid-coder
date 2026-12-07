"""Detects --no-verify on hook-running git subcommands."""

from hooks.git_hook_gate.git_bypass_checking import GitBypassChecking
from hooks.git_hook_gate.git_invocation import GitInvocation

_FLAG = "--no-verify"
_MINIMUM_ABBREVIATION = len("--no-ve")

"""
solid-name: NoVerifyPolicy
solid-category: service
solid-description: Reports --no-verify, including unique abbreviations, on subcommands that run git hooks.
"""


class NoVerifyPolicy(GitBypassChecking):
    def __init__(self, subcommands: frozenset[str]) -> None:
        self._subcommands = subcommands

    def check(self, invocation: GitInvocation) -> str | None:
        if invocation.subcommand not in self._subcommands:
            return None
        if any(self._is_no_verify(option) for option in invocation.options):
            return f"git {invocation.subcommand} --no-verify"
        return None

    def _is_no_verify(self, option: str) -> bool:
        return len(option) >= _MINIMUM_ABBREVIATION and _FLAG.startswith(option)
