"""Detects inline environment that disables Lefthook."""

from hooks.git_hook_gate.git_bypass_checking import GitBypassChecking
from hooks.git_hook_gate.git_invocation import GitInvocation

_DISABLED_VALUES = frozenset({"0", "false"})

"""
solid-name: LefthookEnvPolicy
solid-category: service
solid-description: Reports inline LEFTHOOK=0 on any git command and inline LEFTHOOK_EXCLUDE or LEFTHOOK_SKIP on hook-running subcommands.
"""


class LefthookEnvPolicy(GitBypassChecking):
    def __init__(
        self, filter_variables: frozenset[str], subcommands: frozenset[str]
    ) -> None:
        self._filter_variables = filter_variables
        self._subcommands = subcommands

    def check(self, invocation: GitInvocation) -> str | None:
        environment = invocation.environment
        if environment.get("LEFTHOOK", "").lower() in _DISABLED_VALUES:
            return "LEFTHOOK is disabled inline"
        if invocation.subcommand in self._subcommands:
            for name in self._filter_variables:
                if name in environment:
                    return f"{name} is set inline"
        return None
