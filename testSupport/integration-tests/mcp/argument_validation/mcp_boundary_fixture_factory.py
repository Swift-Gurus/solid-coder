from io import BytesIO

from argument_validation.mcp_boundary_fixture import McpBoundaryFixture
from argument_validation.mcp_rpc_client import McpRpcClient
from argument_validation.mcp_rpc_request_adapter import McpRpcRequestAdapter
from argument_validation.mcp_stream_exchange import McpStreamExchange
from argument_validation.mcp_tool_call_adapter import McpToolCallAdapter
from transport.mcp_server_factory import MCPServerFactory

"""
solid-name: McpBoundaryFixtureFactory
solid-category: unit-test
solid-description: Constructs MCP endpoints for argument-validation integration tests.
"""


class McpBoundaryFixtureFactory:
    def make(self) -> McpBoundaryFixture:
        incoming, outgoing = BytesIO(), BytesIO()
        server = MCPServerFactory(stdin=incoming, stdout=outgoing).build("test")
        exchange = McpStreamExchange(server, incoming, outgoing)
        return McpBoundaryFixture(
            server,
            McpRpcClient(McpRpcRequestAdapter(exchange), McpToolCallAdapter(exchange)),
        )
