from dataclasses import dataclass

from argument_validation.mcp_rpc_client import McpRpcClient
from transport.mcp_transport import MCPServer

"""
solid-name: McpBoundaryFixture
solid-category: model
solid-description: Carries a registered MCP endpoint and its request client.
"""


@dataclass(frozen=True)
class McpBoundaryFixture:
    server: MCPServer
    client: McpRpcClient
