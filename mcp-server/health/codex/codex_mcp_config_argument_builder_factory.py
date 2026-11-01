"""Assembles Codex MCP configuration translation and its policy dependencies."""

import re

from codex_config_argument_building import CodexConfigArgumentBuilding
from codex_mcp_config_argument_builder import CodexMcpConfigArgumentBuilder
from health.codex.policy.codex_config_key_formatter import CodexConfigKeyFormatter
from health.codex.policy.codex_mcp_namespace_formatter import CodexMcpNamespaceFormatter
from health.codex.policy.codex_mcp_tool_selector import CodexMcpToolSelector
from llama.json_deserializer import JsonDeserializer
from llama.json_serializer import JsonSerializer

"""
solid-name: CodexMcpConfigArgumentBuilderFactory
solid-category: factory
solid-description: Assembles Codex MCP configuration translation dependencies.
"""


class CodexMcpConfigArgumentBuilderFactory:
    def make(self) -> CodexConfigArgumentBuilding:
        serializer = JsonSerializer()
        namespace = CodexMcpNamespaceFormatter(re.compile(r"[^A-Za-z0-9_]").sub)
        valid_name = re.compile(r"[A-Za-z0-9_-]+").fullmatch
        key = CodexConfigKeyFormatter(valid_name, serializer)
        selector = CodexMcpToolSelector(namespace.format, valid_name)
        return CodexMcpConfigArgumentBuilder(
            deserializer=JsonDeserializer(),
            serializer=serializer,
            namespace=namespace.format,
            key=key.format,
            selection=selector.select,
        )
