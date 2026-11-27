"""Binds configured review arguments to the server-created workflow run."""

from hc_checker import ClaudeRunning
from workflow_runner_building import WorkflowRunnerBuilding
from workflow_runner_creating import WorkflowRunnerCreating

"""
solid-name: StrategyWorkflowRunnerFactory
solid-category: factory
solid-description: Constructs isolated workflow review runners.
"""


class StrategyWorkflowRunnerFactory(WorkflowRunnerCreating):
    def __init__(
        self,
        strategy: WorkflowRunnerBuilding,
        mcp_config: str,
        allowed_tools: str,
        session_id: str,
        file_path: str,
        cwd: str,
    ) -> None:
        self._strategy = strategy
        self._mcp_config = mcp_config
        self._allowed_tools = allowed_tools
        self._session_id = session_id
        self._file_path = file_path
        self._cwd = cwd

    def make(self, run_id: str) -> ClaudeRunning:
        return self._strategy.make_workflow_runner(
            run_id=run_id,
            mcp_config=self._mcp_config,
            allowed_tools=self._allowed_tools,
            session_id=self._session_id,
            file_path=self._file_path,
            cwd=self._cwd,
        )
