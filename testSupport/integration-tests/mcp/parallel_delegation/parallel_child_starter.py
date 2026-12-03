"""Starts offered parallel child workflows through registered MCP tools."""

from parallel_delegation.child_workflow import DelegationChildWorkflow
from parallel_delegation.mcp_endpoint import DelegationMcpEndpoint

"""
solid-name: ParallelChildStarter
solid-category: unit-test
solid-spec: [SPEC-081]
solid-description: Starts native child workflows from the owner's issued delegation offers.
"""


class ParallelChildStarter:
    def start(self, project, calls):
        children = []
        for call in calls:
            endpoint = DelegationMcpEndpoint(
                project.root, call["arguments"]["delegation_id"]
            )
            started = endpoint.call(call["tool"], call["arguments"])
            children.append(DelegationChildWorkflow(endpoint, call, started))
        return children
