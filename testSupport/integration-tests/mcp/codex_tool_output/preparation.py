"""Stages an isolated credential-free client and synthetic MCP evidence."""

import os
import sys
from datetime import UTC, datetime
from pathlib import Path

from harness.serialization.json_loading import JsonLoading
from serialization.json_serializer import JsonSerializing

from testSupport.harness.session.live_session_artifact_scope import (
    LiveSessionArtifactScope,
)
from testSupport.harness.session.live_session_request import LiveSessionRequest

"""
solid-name: LoopbackTransportPreparation
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Stages isolated client metadata and synthetic transport evidence without credentials.
"""


class LoopbackTransportPreparation:
    def __init__(
        self,
        root: Path,
        fixtures: Path,
        loader: JsonLoading,
        serializer: JsonSerializing,
    ) -> None:
        self._root = root
        self._fixtures = fixtures
        self._loader = loader
        self._serializer = serializer

    def prepare(
        self, artifacts: Path, limit: int
    ) -> tuple[LiveSessionRequest, dict[str, str]]:
        home = artifacts / "home"
        project = artifacts / "project"
        temporary = artifacts / "temp"
        for directory in (home, project, temporary):
            directory.mkdir()
        catalog = self._loader.safe_load(
            (self._fixtures / "model-catalog.json").read_text()
        )
        catalog["fetched_at"] = datetime.now(UTC).isoformat()
        (home / "models_cache.json").write_text(self._serializer.serialize(catalog))
        rows = [f"row-{index:04d} alpha beta gamma delta" for index in range(3000)]
        rows.insert(0, "BEGIN_SENTINEL")
        rows.insert(1501, "MIDDLE_SENTINEL")
        rows.append("END_SENTINEL")
        (artifacts / "payload.json").write_text(
            self._serializer.serialize({"payload": "\n".join(rows)})
        )
        config = self._serializer.serialize(
            {
                "mcpServers": {
                    "probe-flow": {
                        "command": sys.executable,
                        "args": [
                            str(self._fixtures / "mcp_server.py"),
                            str(self._root / "mcp-server"),
                            str(artifacts),
                        ],
                    }
                }
            }
        )
        request = LiveSessionRequest(
            prompt="Probe transport.",
            artifact_scope=LiveSessionArtifactScope(
                domain="offline", scenario="codex-tool-output"
            ),
            project_root=project,
            plugin_root=self._root,
            model=catalog["models"][0]["slug"],
            timeout=30,
            allowed_tools="mcp__probe-flow__flow_next",
            mcp_config=config,
            tool_output_token_limit=limit,
        )
        environment = {
            "PATH": os.environ["PATH"],
            "CODEX_HOME": str(home),
            "HOME": str(home),
            "TMPDIR": str(temporary),
        }
        return request, environment
