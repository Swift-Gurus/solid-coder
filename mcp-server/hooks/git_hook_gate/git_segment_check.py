"""Applies git bypass policies to git command segments."""

from hooks.git_hook_gate.git_bypass_checking import GitBypassChecking
from hooks.git_hook_gate.git_invocation_reading import GitInvocationReading
from hooks.git_hook_gate.shell_segment_checking import ShellSegmentChecking
from hooks.shell_write.shell_command import ShellCommand

"""
solid-name: GitSegmentCheck
solid-category: service
solid-description: Reads a segment as a git invocation and returns the first bypass policy reason that applies.
"""


class GitSegmentCheck(ShellSegmentChecking):
    def __init__(
        self, reader: GitInvocationReading, policies: tuple[GitBypassChecking, ...]
    ) -> None:
        self._reader = reader
        self._policies = policies

    def check(self, segment: ShellCommand) -> str | None:
        invocation = self._reader.read(segment)
        if invocation is None:
            return None
        return next(
            (reason for p in self._policies if (reason := p.check(invocation))), None
        )
