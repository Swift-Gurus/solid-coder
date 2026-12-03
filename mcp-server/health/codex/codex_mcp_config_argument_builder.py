"""Translates health MCP configuration into Codex CLI overrides."""

from collections.abc import Callable

from codex_config_argument_building import CodexConfigArgumentBuilding
from defaults.constants import DEFAULT_TOOL_OUTPUT_TOKEN_LIMIT
from llama.json_deserializer import JsonDeserializing
from llama.json_serializer import JsonSerializing

"""
solid-name: CodexMcpConfigArgumentBuilder
solid-category: adapter
solid-description: Translates session server configuration into command-line override arguments.
solid-tags: [hook, llm]
"""


class CodexMcpConfigArgumentBuilder(CodexConfigArgumentBuilding):
    def __init__(
        self,
        deserializer: JsonDeserializing,
        serializer: JsonSerializing,
        namespace: Callable[[str], str],
        key: Callable[[str], str],
        selection: Callable[[list[str], str], dict[str, list[str]] | None],
    ) -> None:
        self._deserializer = deserializer
        self._serializer = serializer
        self._namespace = namespace
        self._key = key
        self._selection = selection

    def build(
        self,
        mcp_config: str,
        *,
        allowed_tools: str = "",
        tool_output_token_limit: int = DEFAULT_TOOL_OUTPUT_TOKEN_LIMIT,
    ) -> list[str]:
        configuration = (
            self._deserializer.deserialize(mcp_config.encode("utf-8"))
            if mcp_config.strip()
            else {}
        )
        servers = (configuration or {}).get("mcpServers", {})
        selected = self._selection(list(servers), allowed_tools)
        arguments: list[str] = []
        for name, server in servers.items():
            prefix = f"mcp_servers.{self._key(name)}"
            command = self._serializer.serialize(server["command"])
            server_arguments = self._serializer.serialize(server.get("args", []))
            arguments.extend(["-c", f"{prefix}.command={command}"])
            arguments.extend(["-c", f"{prefix}.args={server_arguments}"])
            arguments.extend(["-c", f"{prefix}.required=true"])
            arguments.extend(["-c", f"{prefix}.startup_timeout_sec=30"])
            if name == "solid-coder-flow-engine":
                arguments.extend(["-c", f"{prefix}.tool_timeout_sec=950"])
            for variable, value in server.get("env", {}).items():
                arguments.extend(
                    [
                        "-c",
                        f"{prefix}.env.{self._key(variable)}={self._serializer.serialize(value)}",
                    ]
                )
            if selected is not None:
                tools = selected[name]
                arguments.extend(
                    [
                        "-c",
                        f"{prefix}.enabled_tools={self._serializer.serialize(tools)}",
                    ]
                )
                for tool in tools:
                    arguments.extend(
                        [
                            "-c",
                            f"{prefix}.tools.{self._key(tool)}.output_token_limit={tool_output_token_limit}",
                        ]
                    )
        if selected is not None:
            namespaces = [
                self._namespace(name) for name, tools in selected.items() if tools
            ]
            arguments.extend(
                [
                    "-c",
                    "features.code_mode.direct_only_tool_namespaces="
                    + self._serializer.serialize(namespaces),
                ]
            )
        return arguments
