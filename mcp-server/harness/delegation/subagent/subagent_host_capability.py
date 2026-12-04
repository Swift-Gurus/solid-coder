"""Carries explicitly reported native subagent availability and capacity."""

from dataclasses import dataclass

CLAUDE_WORKFLOW_AGENT = "solid-coder-workflow"

"""
solid-name: SubagentHostCapability
solid-category: model
solid-spec: [SPEC-080]
solid-description: Describes reported native launch availability and the number of concurrent assignments the driver can own.
"""


@dataclass(frozen=True)
class SubagentHostCapability:
    available: bool | None = None
    max_subagents: int | None = None
