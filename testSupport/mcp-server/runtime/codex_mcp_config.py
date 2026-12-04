"""
solid-name: CodexMcpConfig
solid-category: unit-test
solid-description: Resolves and loads the Codex MCP configuration referenced by the Codex plugin manifest.
"""

import json
from pathlib import Path


class CodexMcpConfig:
    """Reads the Codex MCP config location from the manifest instead of hardcoding it."""

    MANIFEST = ".codex-plugin/plugin.json"

    def __init__(self, plugin_root: Path) -> None:
        self._root = plugin_root

    @property
    def path(self) -> Path:
        manifest = json.loads((self._root / self.MANIFEST).read_text(encoding="utf-8"))
        return (self._root / manifest["mcpServers"]).resolve()

    def text(self) -> str:
        return self.path.read_text(encoding="utf-8")

    def load(self) -> dict:
        return json.loads(self.text())
