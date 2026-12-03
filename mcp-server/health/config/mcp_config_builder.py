"""
solid-name: mcp_config_builder
solid-category: utility
solid-tags: [hook]
solid-description: Builds MCP server configuration for isolated model sessions.
"""

from __future__ import annotations

import sys
from pathlib import Path

_MCP_DIR = Path(__file__).resolve().parents[2]
_MODULE_DIR = Path(__file__).resolve().parent
for _d in (_MCP_DIR, _MODULE_DIR):
    if str(_d) not in sys.path:
        sys.path.insert(0, str(_d))

from mcp_config_profile import McpConfigProfile
from serialization.json_serializer import JsonSerializing

"""
solid-name: McpConfigBuilder
solid-category: utility
solid-spec: [SPEC-014, SPEC-036]
solid-description: Provides the selected MCP capability configuration for an isolated model session.
"""


class McpConfigBuilder:
    def __init__(
        self,
        project_root: Path,
        profile: McpConfigProfile,
        serializer: JsonSerializing,
        executable: str = sys.executable,
    ) -> None:
        self._project_root = project_root
        self._profile = profile
        self._serializer = serializer
        self._executable = executable

    def build(self, worker_environment: dict[str, str] | None = None) -> str:
        if self._profile is McpConfigProfile.GATE_FLOW:
            servers = {
                "solid-coder-flow-engine": {
                    "command": self._executable,
                    **({"env": worker_environment} if worker_environment else {}),
                    "args": [
                        str(
                            self._project_root
                            / "mcp-server"
                            / "flow_engine"
                            / "server.py"
                        )
                    ],
                }
            }
        else:
            servers = {
                "docs": {
                    "command": self._executable,
                    "args": [
                        str(self._project_root / "mcp-server" / "docs" / "server.py")
                    ],
                },
                "pipeline": {
                    "command": self._executable,
                    "env": {"SOLID_CODER_SESSION_TYPE": "health_check"},
                    "args": [
                        str(
                            self._project_root / "mcp-server" / "pipeline" / "server.py"
                        )
                    ],
                },
            }
        return self._serializer.serialize({"mcpServers": servers})
