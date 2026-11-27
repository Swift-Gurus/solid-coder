from dataclasses import dataclass
from pathlib import Path
from unittest.mock import Mock

from argument_validation.mcp_boundary_fixture import McpBoundaryFixture
from harness.flow.flow_start_result import FlowStartResult
from harness.run.flow_run_orchestrating import FlowRunOrchestrating

"""
solid-name: FlowArgumentFixture
solid-category: unit-test
solid-description: Carries an aggregate run and observations for MCP argument recovery tests.
"""


@dataclass(frozen=True)
class FlowArgumentFixture:
    boundary: McpBoundaryFixture
    flow: FlowRunOrchestrating
    observed: Mock
    started: FlowStartResult
    events: Path
    parameters: dict
    malformed_call: dict
