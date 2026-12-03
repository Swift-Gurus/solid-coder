"""Carries the open assignments and issued worker calls for one frontier."""

from dataclasses import dataclass, field

from harness.delegation.delegation_start_call import DelegationStartCall

"""
solid-name: DelegationFrontierState
solid-category: model
solid-spec: [SPEC-080]
solid-description: Carries outstanding child count and dispatch calls at the current parent workflow frontier.
"""


@dataclass(frozen=True)
class DelegationFrontierState:
    outstanding: int = 0
    calls: list[DelegationStartCall] = field(default_factory=list)
