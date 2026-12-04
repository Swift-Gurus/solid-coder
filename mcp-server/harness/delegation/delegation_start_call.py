"""Carries an issued MCP instruction for a delegated start."""

from dataclasses import dataclass

from harness.delegation.delegation_start_arguments import DelegationStartArguments

"""
solid-name: DelegationStartCall
solid-category: model
solid-spec: [SPEC-080]
solid-description: Carries the exact MCP tool name and arguments used by a delegated workflow worker.
"""


@dataclass(frozen=True)
class DelegationStartCall:
    arguments: DelegationStartArguments
    tool: str = "flow_start"
