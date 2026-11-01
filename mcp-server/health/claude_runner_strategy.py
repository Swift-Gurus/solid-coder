"""
solid-description: Strategy for creating Claude-based runners.
solid-category: service
solid-tags: [hook]
"""

from functools import partial

from defaults.constants import DEFAULT_TOOL_OUTPUT_TOKEN_LIMIT
from hc_checker import ClaudeRunner, ClaudeRunning
from hooks.support.hook_utils import run_claude_bare
from runner_strategy_base import RunnerStrategyBase

"""
solid-name: ClaudeRunnerStrategy
solid-category: service
solid-description: Creates configured Claude review runners.
"""


class ClaudeRunnerStrategy(RunnerStrategyBase):
    """Runs health checks via claude -p bare sessions."""

    def __init__(
        self,
        model: str = "",
        tool_output_token_limit: int = DEFAULT_TOOL_OUTPUT_TOKEN_LIMIT,
    ) -> None:
        self._model = model
        self._tool_output_token_limit = tool_output_token_limit

    def make_runner(
        self,
        mcp_config: str,
        allowed_tools: str,
        session_id: str = "",
        file_path: str = "",
        cwd: str = "",
    ) -> ClaudeRunning:
        return ClaudeRunner(
            mcp_config=mcp_config,
            allowed_tools=allowed_tools,
            fn=partial(
                run_claude_bare,
                tool_output_token_limit=self._tool_output_token_limit,
            ),
            model=self._model,
            cwd=cwd,
        )
