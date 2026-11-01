"""Assembles isolated Codex review runners."""

from pathlib import Path

from codex_command_builder import CodexCommandBuilder
from codex_command_executor import CodexCommandExecutor
from codex_execution_validator import CodexExecutionValidator
from codex_mcp_config_argument_builder_factory import (
    CodexMcpConfigArgumentBuilderFactory,
)
from codex_prompt_artifact_user import CodexPromptArtifactUser
from codex_prompt_executor import CodexPromptExecutor
from codex_temp_file_manager import CodexTempFileManager
from defaults.constants import DEFAULT_TOOL_OUTPUT_TOKEN_LIMIT
from hc_checker import ClaudeRunning
from hc_codex_runner import CodexRunner
from hooks.support.hook_utils import SubprocessAdapter, solid_coder_project_dir
from process.subprocess.subprocess_error_factory import SubprocessErrorFactory
from utils.debug_logger import DebugLogger

"""
solid-name: CodexRunnerFactory
solid-category: service
solid-description: Assembles isolated Codex review execution dependencies.
"""


class CodexRunnerFactory:
    def make(
        self,
        model: str = "",
        timeout: int = 300,
        cwd: str = "",
        mcp_config: str = "",
        tool_output_token_limit: int = DEFAULT_TOOL_OUTPUT_TOKEN_LIMIT,
        allowed_tools: str = "",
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
                ),
                artifact_user=CodexPromptArtifactUser(prompt_session=temp_files),
                command_executor=CodexCommandExecutor(
                    subprocess_runner=SubprocessAdapter(),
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
