"""Assembles production review runners with shared subprocess capture."""

from functools import partial
from pathlib import Path

from codex_runner_factory import CodexRunnerFactory
from codex_runner_strategy import CodexRunnerStrategy
from process.subprocess.subprocess_adapter import SubprocessAdapter
from production_child.session_runners_creating import WorkflowSessionRunnersCreating
from strategy_workflow_runner_factory import StrategyWorkflowRunnerFactory
from workflow_runner_creating import WorkflowRunnerCreating

from testSupport.harness.session.codex.output_writer import CodexSessionOutputWriter
from testSupport.harness.session.live_session_request import LiveSessionRequest

"""
solid-name: ProductionWorkflowRunnerFactory
solid-category: unit-test
solid-description: Constructs captured production workflow runners.
"""


class ProductionWorkflowRunnerFactory(WorkflowSessionRunnersCreating):
    def __init__(self, arguments: tuple[str, ...] = ()) -> None:
        self._arguments = arguments

    def make(
        self,
        request: LiveSessionRequest,
        environment: dict[str, str],
        artifacts: Path,
    ) -> WorkflowRunnerCreating:
        process = SubprocessAdapter(
            environment=environment,
            capture=partial(CodexSessionOutputWriter().write, artifacts),
            arguments=self._arguments,
        )
        strategy = CodexRunnerStrategy(
            model=request.model,
            timeout=request.timeout,
            runner_factory=CodexRunnerFactory(subprocess_runner=process).make,
            tool_output_token_limit=request.tool_output_token_limit,
        )
        return StrategyWorkflowRunnerFactory(
            strategy,
            request.mcp_config,
            request.allowed_tools,
            "stop-test-parent",
            "",
            str(request.project_root),
        )
