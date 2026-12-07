"""Applies environment bypass policies to exported variables."""

from hooks.git_hook_gate.environment_assignment import EnvironmentAssignment
from hooks.git_hook_gate.git_bypass_checking import GitBypassChecking
from hooks.git_hook_gate.git_invocation import GitInvocation
from hooks.git_hook_gate.shell_segment_checking import ShellSegmentChecking
from hooks.shell_write.shell_command import ShellCommand

"""
solid-name: ExportedEnvSegmentCheck
solid-category: service
solid-description: Treats variables set by an export segment as if they were set inline on git commit and applies the environment policies.
"""


class ExportedEnvSegmentCheck(ShellSegmentChecking):
    def __init__(
        self,
        assignments: EnvironmentAssignment,
        policies: tuple[GitBypassChecking, ...],
        subcommand: str,
    ) -> None:
        self._assignments = assignments
        self._policies = policies
        self._subcommand = subcommand

    def check(self, segment: ShellCommand) -> str | None:
        if segment.executable != "export":
            return None
        parsed = (self._assignments.parse(word) for word in segment.arguments[1:])
        invocation = GitInvocation(
            subcommand=self._subcommand,
            environment=dict(pair for pair in parsed if pair),
        )
        return next(
            (reason for p in self._policies if (reason := p.check(invocation))), None
        )
