"""
solid-description: Strategy for creating Claude-based runners.
solid-category: service
solid-tags: [hook]
"""

import json
import shlex
import sys
from functools import partial
from pathlib import Path

from defaults.constants import DEFAULT_TOOL_OUTPUT_TOKEN_LIMIT
from harness.delegation.subagent.subagent_host_capability import CLAUDE_WORKFLOW_AGENT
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

    def make_linked_runner(
        self,
        *,
        run_id: str,
        mcp_config: str,
        allowed_tools: str,
        cwd: str,
        native_subagent_limit: int,
    ) -> ClaudeRunning:
        stop_script = Path(__file__).resolve().parents[1] / "hooks/on_stop.py"
        command = shlex.join([sys.executable, str(stop_script), "--run-id", run_id])
        settings = json.dumps(
            {"hooks": {"Stop": [{"hooks": [{"type": "command", "command": command}]}]}}
        )
        agent_name = CLAUDE_WORKFLOW_AGENT
        agents = json.dumps(
            {
                agent_name: {
                    "description": "Drive one issued linked Solid Coder workflow",
                    "prompt": (
                        "Execute the assigned flow_start instruction, then use its returned "
                        "child run_id for every flow_next until that run reports terminal status. "
                        "Report native launch failures through the owning workflow."
                    ),
                    "tools": [f"Agent({agent_name})", *allowed_tools.split(",")],
                    "mcpServers": ["solid-coder-flow-engine"],
                }
            }
        )
        return ClaudeRunner(
            mcp_config=mcp_config,
            allowed_tools=f"Agent({agent_name}),{allowed_tools}",
            fn=partial(
                run_claude_bare,
                tool_output_token_limit=self._tool_output_token_limit,
                strict_mcp_config=True,
                built_in_tools="Agent" if native_subagent_limit else "",
                bare_session=False,
                session_settings=settings,
                session_agents=agents,
                session_agent=agent_name,
            ),
            model=self._model,
            cwd=cwd,
        )
