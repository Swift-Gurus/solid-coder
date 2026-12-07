"""Detects git config environment overrides of core.hooksPath."""

from hooks.git_hook_gate.git_bypass_checking import GitBypassChecking
from hooks.git_hook_gate.git_invocation import GitInvocation

_KEY = "core.hookspath"
_KEY_PREFIX = "GIT_CONFIG_KEY_"

"""
solid-name: GitConfigEnvPolicy
solid-category: service
solid-description: Reports GIT_CONFIG_PARAMETERS or GIT_CONFIG_KEY_n environment values that set core.hooksPath.
"""


class GitConfigEnvPolicy(GitBypassChecking):
    def check(self, invocation: GitInvocation) -> str | None:
        for name, value in invocation.environment.items():
            lowered = value.lower()
            if name == "GIT_CONFIG_PARAMETERS" and _KEY in lowered:
                return "core.hooksPath set through GIT_CONFIG_PARAMETERS"
            if name.startswith(_KEY_PREFIX) and lowered == _KEY:
                return f"core.hooksPath set through {name}"
        return None
