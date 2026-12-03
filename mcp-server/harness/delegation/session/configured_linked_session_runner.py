"""Runs a linked workflow through the configured project backend."""

from pathlib import Path

from harness.delegation.delegation_record import DelegationRecord
from harness.delegation.session.linked_session_running import LinkedSessionRunning
from harness.delegation.subagent.subagent_host_capability import CLAUDE_WORKFLOW_AGENT
from harness.delegation.subagent.subagent_host_capability_reader import (
    NATIVE_SUBAGENT_SLOTS_ENV,
)
from harness.session.session_delegate_runner import WORKFLOW_MCP_TOOLS
from hc_runner_factory import select_strategy
from health.config.solid_coder_config_loader import SolidCoderConfigLoading
from mcp_config_builder import McpConfigBuilder

"""
solid-name: ConfiguredLinkedSessionRunner
solid-category: service
solid-spec: [SPEC-080]
solid-description: Drives the issued workflow in an immutable project with the backend's scoped workflow tools.
"""


class ConfiguredLinkedSessionRunner(LinkedSessionRunning):
    def __init__(
        self,
        configuration: SolidCoderConfigLoading,
        mcp_config: McpConfigBuilder,
    ) -> None:
        self._configuration = configuration
        self._mcp_config = mcp_config

    def run(self, project: Path, record: DelegationRecord, prompt: str) -> str | None:
        config = self._configuration.load(cwd=project)
        strategy = select_strategy(lambda: config)
        backend = config.llm.backend.lower()
        if backend == "local":
            return "Configured local backend does not expose workflow MCP execution"
        slots = config.flow_engine.max_parallel_sessions
        mcp_config = self._mcp_config.build(
            {
                NATIVE_SUBAGENT_SLOTS_ENV: str(slots),
                "CLAUDE_PROJECT_DIR": str(project),
            }
        )
        runner = strategy.make_linked_runner(
            run_id=record.attempt.child_run_id,
            mcp_config=mcp_config,
            allowed_tools=WORKFLOW_MCP_TOOLS,
            cwd=str(project),
            native_subagent_limit=slots,
        )
        if backend == "claude":
            prompt = (
                f"For native launches, use Agent with subagent_type {CLAUDE_WORKFLOW_AGENT}.\n\n"
                + prompt
            )
        receipt = runner.run(prompt, config.llm.timeout)
        return (
            None
            if receipt is not None
            else "Configured session returned no transport result"
        )
