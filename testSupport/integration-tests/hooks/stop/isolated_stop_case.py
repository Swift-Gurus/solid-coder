"""Dependencies for one persisted isolated Stop scenario."""

from dataclasses import dataclass
from pathlib import Path

from argument_validation.mcp_rpc_client import McpRpcClient
from harness.run.flow_run_orchestrating import FlowRunOrchestrating
from stop_calling import StopCalling

"""
solid-name: IsolatedStopCase
solid-category: unit-test
solid-description: Describes an isolated workflow stopping scenario.
"""


@dataclass(frozen=True)
class IsolatedStopCase:
    flow: FlowRunOrchestrating
    workflow: str
    isolated_runs: Path
    client: StopCalling
    mcp: McpRpcClient
