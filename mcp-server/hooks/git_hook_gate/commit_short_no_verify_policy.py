"""Detects the -n short flag on git commit."""

from hooks.git_hook_gate.git_bypass_checking import GitBypassChecking
from hooks.git_hook_gate.git_invocation import GitInvocation

"""
solid-name: CommitShortNoVerifyPolicy
solid-category: service
solid-description: Reports -n as a standalone or clustered short flag of git commit, ignoring letters that start an option value.
"""


class CommitShortNoVerifyPolicy(GitBypassChecking):
    def __init__(self, value_letters: frozenset[str]) -> None:
        self._value_letters = value_letters

    def check(self, invocation: GitInvocation) -> str | None:
        if invocation.subcommand != "commit":
            return None
        if any(self._has_flag(option) for option in invocation.options):
            return "git commit -n"
        return None

    def _has_flag(self, option: str) -> bool:
        if option.startswith("--"):
            return False
        for letter in option[1:]:
            if letter in self._value_letters:
                return False
            if letter == "n":
                return True
        return False
