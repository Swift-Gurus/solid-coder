"""Runs the real scoped Codex driver through the shared live capture lifecycle."""

from functools import partial
from pathlib import Path

from harness.delegation.subagent.subagent_host_capability_reader import (
    NATIVE_SUBAGENT_SLOTS_ENV,
)
from harness.session.session_delegate_runner import WORKFLOW_MCP_TOOLS
from health.codex.codex_runner_factory import CodexRunnerFactory
from mcp_config_builder import McpConfigBuilder
from mcp_config_profile import McpConfigProfile
from process.subprocess.subprocess_adapter import SubprocessAdapter
from serialization.json_serializer import JsonSerializer

from testSupport.harness.session.codex.output_writer import CodexSessionOutputWriter
from testSupport.harness.session.codex.session_executing import CodexSessionExecuting
from testSupport.harness.session.live_session_request import LiveSessionRequest

"""
solid-name: ConfiguredDelegationCodexExecution
solid-category: test-support
solid-spec: [SPEC-080]
solid-description: Captures a production-scoped Codex workflow session and propagates isolated state into every worker.
"""


class ConfiguredDelegationCodexExecution(CodexSessionExecuting):
    def __init__(self, run_id: str, state_environment: dict[str, str]) -> None:
        self._run_id = run_id
        self._state_environment = state_environment

    def execute(
        self,
        request: LiveSessionRequest,
        environment: dict[str, str],
        result_path: Path,
        artifacts: Path,
    ) -> str:
        scoped = McpConfigBuilder(
            request.plugin_root, McpConfigProfile.GATE_FLOW, JsonSerializer()
        ).build(
            {
                **self._state_environment,
                NATIVE_SUBAGENT_SLOTS_ENV: "2",
                "CODEX_HOME": environment["CODEX_HOME"],
            }
        )
        process = SubprocessAdapter(
            environment={**environment, **self._state_environment},
            capture=partial(CodexSessionOutputWriter().write, artifacts),
        )
        runner = CodexRunnerFactory(subprocess_runner=process).make(
            model=request.model,
            timeout=request.timeout,
            cwd=str(request.project_root),
            run_id=self._run_id,
            mcp_config=scoped,
            allowed_tools=WORKFLOW_MCP_TOOLS,
            native_subagent_limit=2,
            tool_output_token_limit=request.tool_output_token_limit,
        )
        outcome = runner.run(request.prompt, request.timeout)
        if outcome is None:
            raise RuntimeError("Configured Codex workflow driver returned no result")
        result_path.write_text(outcome)
        return (artifacts / "codex-events.jsonl").read_text()
