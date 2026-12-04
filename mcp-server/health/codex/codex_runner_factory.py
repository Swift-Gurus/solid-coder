"""Assembles isolated Codex review runners."""

import sys
from pathlib import Path

from codex_command_builder import CodexCommandBuilder
from codex_command_executor import CodexCommandExecutor
from codex_execution_validator import CodexExecutionValidator
from codex_mcp_config_argument_builder_factory import (
    CodexMcpConfigArgumentBuilderFactory,
)
from codex_prompt_artifact_user import CodexPromptArtifactUser
from codex_prompt_executor import CodexPromptExecutor
from codex_stop_hook_argument_builder import CodexStopHookArgumentBuilder
from codex_temp_file_manager import CodexTempFileManager
from defaults.constants import (
    DEFAULT_HOOK_TIMEOUT_SECONDS,
    DEFAULT_TOOL_OUTPUT_TOKEN_LIMIT,
)
from hc_checker import ClaudeRunning
from hc_codex_runner import CodexRunner
from hooks.support.hook_utils import SubprocessAdapter, solid_coder_project_dir
from process.subprocess.subprocess_error_factory import SubprocessErrorFactory
from process.subprocess.subprocess_running import SubprocessRunning
from serialization.json_serializer import JsonSerializer
from utils.debug_logger import DebugLogger

"""
solid-name: CodexRunnerFactory
solid-category: service
solid-description: Assembles isolated Codex review execution dependencies.
"""


class CodexRunnerFactory:
    def __init__(self, subprocess_runner: SubprocessRunning | None = None) -> None:
        self._subprocess_runner = subprocess_runner

    def make(
        self,
        model: str = "",
        timeout: int = 300,
        cwd: str = "",
        mcp_config: str = "",
        tool_output_token_limit: int = DEFAULT_TOOL_OUTPUT_TOKEN_LIMIT,
        allowed_tools: str = "",
        run_id: str | None = None,
        native_subagent_limit: int | None = None,
    ) -> ClaudeRunning:
        temp_files = CodexTempFileManager()
        return CodexRunner(
            prompt_executor=CodexPromptExecutor(
                command_builder=CodexCommandBuilder(
                    model=model,
                    mcp_config=mcp_config,
                    config_argument_builder=CodexMcpConfigArgumentBuilderFactory().make(),
                    tool_output_token_limit=tool_output_token_limit,
                    allowed_tools=allowed_tools,
                    native_subagent_limit=native_subagent_limit,
                    hook_arguments=(
                        CodexStopHookArgumentBuilder(
                            run_id=run_id,
                            executable=sys.executable,
                            script=Path(__file__).resolve().parents[3]
                            / "mcp-server/hooks/on_stop.py",
                            timeout=DEFAULT_HOOK_TIMEOUT_SECONDS,
                            serializer=JsonSerializer(),
                        )
                        if run_id is not None
                        else None
                    ),
                ),
                artifact_user=CodexPromptArtifactUser(prompt_session=temp_files),
                command_executor=CodexCommandExecutor(
                    subprocess_runner=(
                        self._subprocess_runner
                        if self._subprocess_runner is not None
                        else SubprocessAdapter()
                    ),
                    execution_validator=CodexExecutionValidator(
                        error_factory=SubprocessErrorFactory(),
                    ),
                    logger=DebugLogger(
                        project_dir_fn=lambda: solid_coder_project_dir(
                            Path(cwd) if cwd else None
                        ),
                        filename="codex-execution.log",
                    ),
                ),
                cwd=cwd,
            ),
        )
