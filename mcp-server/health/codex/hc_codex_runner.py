"""
solid-description: Manages execution of external commands with file-based input and result handling.
solid-category: service
solid-tags: [hook, llm]
"""

import sys
from pathlib import Path

_MCP_DIR = Path(__file__).resolve().parents[2]
_MODULE_DIR = Path(__file__).resolve().parent
for _d in (_MCP_DIR, _MODULE_DIR):
    if str(_d) not in sys.path:
        sys.path.insert(0, str(_d))

from codex_command_builder import CodexCommandBuilder
from codex_command_executor import CodexCommandExecutor
from codex_execution_validator import CodexExecutionValidator
from codex_mcp_config_argument_builder import CodexMcpConfigArgumentBuilder
from codex_prompt_artifact_user import CodexPromptArtifactUser
from codex_prompt_executing import CodexPromptExecuting
from codex_prompt_executor import CodexPromptExecutor
from codex_temp_file_manager import CodexTempFileManager
from hooks.support.hook_utils import SubprocessAdapter, solid_coder_project_dir
from llama.json_deserializer import JsonDeserializer
from llama.json_serializer import JsonSerializer
from process.subprocess.subprocess_error_factory import SubprocessErrorFactory
from utils.debug_logger import DebugLogger

"""
solid-name: CodexRunner
solid-category: service
solid-description: Delegates prompt execution to a configured Codex execution service.
"""


class CodexRunner:
    """Facade: all stored properties are protocol-typed; run() is pure delegation."""

    def __init__(
        self,
        prompt_executor: CodexPromptExecuting,
    ) -> None:
        self._prompt_executor = prompt_executor

    def run(self, prompt: str, timeout: int) -> str | None:
        return self._prompt_executor.execute(prompt, timeout)


def make_codex_runner(
    model: str = "",
    timeout: int = 300,
    cwd: str = "",
    mcp_config: str = "",
) -> CodexRunner:
    """Return a CodexRunner configured with isolated inline health-session servers."""
    temp_files = CodexTempFileManager()
    return CodexRunner(
        prompt_executor=CodexPromptExecutor(
            command_builder=CodexCommandBuilder(
                model=model,
                mcp_config=mcp_config,
                config_argument_builder=CodexMcpConfigArgumentBuilder(
                    deserializer=JsonDeserializer(),
                    serializer=JsonSerializer(),
                ),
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
