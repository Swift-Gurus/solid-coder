from unittest.mock import Mock

from argument_validation.checked_tool_fixture import CheckedToolFixture
from argument_validation.mcp_boundary_fixture_factory import McpBoundaryFixtureFactory

"""
solid-name: CheckedToolFixtureFactory
solid-category: unit-test
solid-description: Creates tool contracts for MCP argument-validation scenarios.
"""


class CheckedToolFixtureFactory:
    def make(self) -> CheckedToolFixture:
        boundary = McpBoundaryFixtureFactory().make()
        handler = Mock(return_value="ok")
        boundary.server.tool(
            name="checked",
            description="Accepts an integer.",
            input_schema={
                "type": "object",
                "properties": {"value": {"type": "integer"}},
                "required": ["value"],
            },
        )(handler)
        return CheckedToolFixture(boundary, handler)
