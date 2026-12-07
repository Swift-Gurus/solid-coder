"""Detects changes to git's core.hooksPath."""

from hooks.git_hook_gate.git_bypass_checking import GitBypassChecking
from hooks.git_hook_gate.git_invocation import GitInvocation

_KEY = "core.hookspath"
_READ_OPTIONS = frozenset({"--get", "--get-all", "--get-regexp", "--list", "-l"})
_WRITE_OPTIONS = frozenset({"--unset", "--unset-all", "--add", "--replace-all"})

"""
solid-name: HooksPathPolicy
solid-category: service
solid-description: Reports core.hooksPath overrides given with git -c or changed through git config.
"""


class HooksPathPolicy(GitBypassChecking):
    def check(self, invocation: GitInvocation) -> str | None:
        if any(
            override.lower().startswith(_KEY)
            for override in invocation.config_overrides
        ):
            return "core.hooksPath override"
        if invocation.subcommand == "config" and self._changes_key(invocation):
            return "git config core.hooksPath"
        return None

    def _changes_key(self, invocation: GitInvocation) -> bool:
        options = set(invocation.options)
        if options & _READ_OPTIONS:
            return False
        positionals = [
            argument
            for argument in invocation.arguments
            if not argument.startswith("-")
        ]
        keys = [p for p in positionals if p.lower().partition("=")[0] == _KEY]
        if not keys:
            return False
        return bool(options & _WRITE_OPTIONS) or len(positionals) > 1 or "=" in keys[0]
