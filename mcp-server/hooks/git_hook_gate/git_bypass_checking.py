"""Defines one rule that detects git hook bypasses."""

from typing import Protocol

from hooks.git_hook_gate.git_invocation import GitInvocation

"""
solid-name: GitBypassChecking
solid-category: abstraction
solid-description: Contract for a rule that returns the reason a git invocation skips hooks, or None.
"""


class GitBypassChecking(Protocol):
    def check(self, invocation: GitInvocation) -> str | None: ...
