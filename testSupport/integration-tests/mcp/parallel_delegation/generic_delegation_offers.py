"""Starts the native child workflows issued by the generic batch."""

from collections.abc import Callable

from parallel_delegation.child_workflow import DelegationChildWorkflow
from parallel_delegation.mcp_endpoint import DelegationMcpEndpoint

"""
solid-name: GenericDelegationOffers
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Starts isolated native workflow children from the batch owner's offers.
"""


class GenericDelegationOffers:
    def __init__(self, check_start: Callable[[dict], None]) -> None:
        self._check_start = check_start

    def start_subagents(self, batch, ready):
        calls = ready["delegations"]
        assert len(calls) == 2
        assert {call["arguments"]["flow"] for call in calls} == {
            "invoice-total",
            "delivery-plan",
        }
        children = {}
        for call in calls:
            arguments = call["arguments"]
            self._check_start(call)
            endpoint = DelegationMcpEndpoint(batch.project, arguments["delegation_id"])
            child = endpoint.call(call["tool"], arguments)
            children[arguments["flow"]] = DelegationChildWorkflow(endpoint, call, child)
        return children
