"""Defines the complete MCP arguments of an issued linked workflow start."""

from dataclasses import dataclass

"""
solid-name: DelegationStartArguments
solid-category: model
solid-spec: [SPEC-080]
solid-description: Names a selected workflow and opaque issued start token for an isolated worker.
"""


@dataclass(frozen=True)
class DelegationStartArguments:
    flow: str
    delegation_id: str
    isolated: bool = True
