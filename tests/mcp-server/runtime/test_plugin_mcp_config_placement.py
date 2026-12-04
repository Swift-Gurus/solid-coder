"""Guards the plugin root against an MCP config that Claude Code would auto-load."""

from importlib import import_module
from pathlib import Path

CodexMcpConfig = import_module(
    "testSupport.mcp-server.runtime.codex_mcp_config"
).CodexMcpConfig

PROJECT_ROOT = Path(__file__).resolve().parents[3]


"""
solid-name: TestPluginMcpConfigPlacement
solid-category: unit-test
solid-description: Keeps the Codex MCP config out of the auto-loaded plugin-root .mcp.json location.
"""


class TestPluginMcpConfigPlacement:
    def test_plugin_root_has_no_auto_loaded_mcp_json(self) -> None:
        """Claude Code auto-loads a plugin-root .mcp.json, duplicating its inline servers."""
        assert not (PROJECT_ROOT / ".mcp.json").exists()

    def test_codex_manifest_references_an_existing_config(self) -> None:
        assert CodexMcpConfig(PROJECT_ROOT).path.is_file()
