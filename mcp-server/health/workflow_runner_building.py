"""Backend construction contract for isolated workflow children."""

from typing import Protocol

from hc_checker import ClaudeRunning

"""
solid-name: WorkflowRunnerBuilding
solid-category: abstraction
solid-description: Contract for constructing configured workflow child runners.
"""


class WorkflowRunnerBuilding(Protocol):
    def make_workflow_runner(
        self,
        *,
        run_id: str,
        mcp_config: str,
        allowed_tools: str,
        session_id: str = "",
        file_path: str = "",
        cwd: str = "",
    ) -> ClaudeRunning: ...
