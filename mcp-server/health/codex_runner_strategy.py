"""
solid-description: Runner strategy that creates health-check runners for local execution.
solid-category: service
solid-tags: [hook]
"""

from collections.abc import Callable

from defaults.constants import DEFAULT_TOOL_OUTPUT_TOKEN_LIMIT
from hc_checker import ClaudeRunning
from runner_strategy_base import RunnerStrategyBase

"""
solid-name: CodexRunnerStrategy
solid-category: service
solid-description: Creates configured health-check execution sessions.
solid-tags: [hook, llm]
"""


class CodexRunnerStrategy(RunnerStrategyBase):
    """Runs health checks via a local Codex agent session."""

    def __init__(
        self,
        model: str,
        timeout: int,
        runner_factory: Callable[..., ClaudeRunning],
        tool_output_token_limit: int = DEFAULT_TOOL_OUTPUT_TOKEN_LIMIT,
    ) -> None:
        self._model = model
        self._timeout = timeout
        self._runner_factory = runner_factory
        self._tool_output_token_limit = tool_output_token_limit

    def make_runner(
        self,
        mcp_config: str,
        allowed_tools: str,
        session_id: str = "",
        file_path: str = "",
        cwd: str = "",
        *,
        run_id: str | None = None,
        native_subagent_limit: int | None = None,
    ) -> ClaudeRunning:
        arguments = {
            "model": self._model,
            "timeout": self._timeout,
            "cwd": cwd,
            "mcp_config": mcp_config,
            "allowed_tools": allowed_tools,
            "tool_output_token_limit": self._tool_output_token_limit,
        }
        if run_id is not None:
            arguments["run_id"] = run_id
        if native_subagent_limit is not None:
            arguments["native_subagent_limit"] = native_subagent_limit
        return self._runner_factory(**arguments)

    def make_workflow_runner(self, *, run_id: str, **arguments) -> ClaudeRunning:
        return self.make_runner(run_id=run_id, **arguments)

    def make_linked_runner(self, *, run_id: str, **arguments) -> ClaudeRunning:
        return self.make_runner(run_id=run_id, **arguments)
