import sys
from pathlib import Path

_MCP_DIR = Path(__file__).resolve().parents[2]
_MODULE_DIR = Path(__file__).resolve().parent
for _d in (_MCP_DIR, _MODULE_DIR):
    if str(_d) not in sys.path:
        sys.path.insert(0, str(_d))

from pathlib import Path

from codex_config_argument_building import CodexConfigArgumentBuilding
from codex_hook_argument_building import CodexHookArgumentBuilding
from defaults.constants import DEFAULT_TOOL_OUTPUT_TOKEN_LIMIT

"""
solid-name: CodexCommandBuilder
solid-category: service
solid-description: Constructs configurable Codex execution commands.
"""


class CodexCommandBuilder:
    """Builds the codex exec command list for a health-check session."""

    def __init__(
        self,
        model: str,
        mcp_config: str,
        config_argument_builder: CodexConfigArgumentBuilding,
        tool_output_token_limit: int = DEFAULT_TOOL_OUTPUT_TOKEN_LIMIT,
        allowed_tools: str = "",
        hook_arguments: CodexHookArgumentBuilding | None = None,
    ) -> None:
        self._model = model
        self._mcp_config = mcp_config
        self._config_argument_builder = config_argument_builder
        self._tool_output_token_limit = tool_output_token_limit
        self._allowed_tools = allowed_tools
        self._hook_arguments = hook_arguments

    def build(self, result_path: Path) -> list:
        """Return the codex exec command, parameterized by output file path."""
        cmd = [
            "codex",
            "exec",
            "--json",
            "--dangerously-bypass-approvals-and-sandbox",
            "--dangerously-bypass-hook-trust",
            "--skip-git-repo-check",
            "--ignore-user-config",
            "--strict-config",
            "-c",
            f"tool_output_token_limit={self._tool_output_token_limit}",
            "-c",
            "features.code_mode.enabled=false",
            "--output-last-message",
            str(result_path),
            "-",
        ]
        cmd += self._config_argument_builder.build(
            self._mcp_config,
            allowed_tools=self._allowed_tools,
            tool_output_token_limit=self._tool_output_token_limit,
        )
        if self._hook_arguments is not None:
            cmd += self._hook_arguments.build()
        if self._model:
            cmd += ["--model", self._model]
        return cmd
