from collections.abc import Callable
from pathlib import Path

from harness.delegation.session.linked_runner_making import LinkedRunnerMaking
from harness.delegation.session.linked_session_backend import LinkedSessionBackend
from harness.delegation.subagent.subagent_host_capability_reader import (
    NATIVE_SUBAGENT_SLOTS_ENV,
)
from health.config.llm_config import LlmConfig
from health.config.solid_coder_config import SolidCoderConfig

"""
solid-name: McpLinkedSessionBackend
solid-category: adapter
solid-spec: [SPEC-080]
solid-description: Executes delegated child sessions within their assigned project context and reports unavailable execution results.
"""


class McpLinkedSessionBackend(LinkedSessionBackend):
    def __init__(
        self,
        configuration: Callable[[dict[str, str]], str],
        runners: Callable[[LlmConfig], LinkedRunnerMaking],
        prompt_prefix: str,
        allowed_tools: str,
    ) -> None:
        self._configuration = configuration
        self._runners = runners
        self._prompt_prefix = prompt_prefix
        self._allowed_tools = allowed_tools

    def run(
        self, project: Path, run_id: str, prompt: str, config: SolidCoderConfig
    ) -> str | None:
        slots = config.flow_engine.max_parallel_sessions
        mcp_config = self._configuration(
            {
                NATIVE_SUBAGENT_SLOTS_ENV: str(slots),
                "CLAUDE_PROJECT_DIR": str(project),
            }
        )
        runner = self._runners(config.llm).make_linked_runner(
            run_id=run_id,
            mcp_config=mcp_config,
            allowed_tools=self._allowed_tools,
            cwd=str(project),
            native_subagent_limit=slots,
        )
        receipt = runner.run(self._prompt_prefix + prompt, config.llm.timeout)
        return (
            None
            if receipt is not None
            else "Configured session returned no transport result"
        )
