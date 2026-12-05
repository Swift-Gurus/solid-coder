"""Exchanges one related tool request and response on a persistent stream."""

from parallel_delegation.linked_flow_connection import LinkedFlowConnection

"""
solid-name: LinkedFlowToolCalls
solid-category: test-support
solid-spec: [SPEC-081]
solid-description: Allocates unique request IDs for synchronous workflow calls on a shared test connection.
"""


class LinkedFlowToolCalls:
    def __init__(self, connection: LinkedFlowConnection) -> None:
        self._connection = connection
        self._request_id = 100

    def call(self, tool: str, arguments: dict) -> dict:
        self._request_id += 1
        self._connection.send_tool(self._request_id, tool, arguments)
        return self._connection.receive_tool(self._request_id)
