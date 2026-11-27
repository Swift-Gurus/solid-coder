from dataclasses import dataclass
from unittest.mock import Mock

from argument_validation.mcp_boundary_fixture import McpBoundaryFixture

"""
solid-name: CheckedToolFixture
solid-category: unit-test
solid-description: Carries a tool endpoint and its invocation observations.
"""


@dataclass(frozen=True)
class CheckedToolFixture:
    boundary: McpBoundaryFixture
    handler: Mock
