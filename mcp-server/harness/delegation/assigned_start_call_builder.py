"""Builds the common issued start call for both worker transports."""

from typing import Protocol

from harness.delegation.delegation_record import DelegationRecord
from harness.delegation.delegation_start_arguments import DelegationStartArguments
from harness.delegation.delegation_start_call import DelegationStartCall

"""
solid-name: AssignedStartCallBuilding
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for building the unique issued MCP call for a persisted delegation attempt.
"""


class AssignedStartCallBuilding(Protocol):
    def build(self, record: DelegationRecord) -> DelegationStartCall: ...


"""
solid-name: AssignedStartCallBuilder
solid-category: service
solid-spec: [SPEC-080]
solid-description: Renders the same isolated flow_start call for hosted workers and native subagents.
"""


class AssignedStartCallBuilder(AssignedStartCallBuilding):
    def build(self, record: DelegationRecord) -> DelegationStartCall:
        return DelegationStartCall(
            DelegationStartArguments(
                flow=record.assignment.invocation.flow,
                delegation_id=record.attempt.delegation_id,
            )
        )
