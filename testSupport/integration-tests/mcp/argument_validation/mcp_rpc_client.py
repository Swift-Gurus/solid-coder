from argument_validation.rpc_requesting import RpcRequesting
from tool.handling.tools_call_handling import ToolsCallHandling

"""
solid-name: McpRpcClient
solid-category: unit-test
solid-description: Provides MCP tool invocation and discovery for integration tests.
"""


class McpRpcClient:
    def __init__(self, requests: RpcRequesting, tools: ToolsCallHandling) -> None:
        self._requests = requests
        self._tools = tools

    def request(self, method: str, params: dict) -> dict:
        return self._requests.request(method, params)

    def call(self, name: str, arguments: dict, meta: dict | None = None) -> dict:
        return self._tools.handle(name, arguments, meta)
