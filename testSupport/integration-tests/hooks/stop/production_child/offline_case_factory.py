"""Constructs local-provider Stop scenarios from existing transport support."""

import os
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

from codex_tool_output.preparation import LoopbackTransportPreparation
from defaults.constants import DEFAULT_TOOL_OUTPUT_TOKEN_LIMIT
from harness.serialization.json_loading import JsonLoader
from mcp_config_builder import McpConfigBuilder
from mcp_config_profile import McpConfigProfile
from production_child.case_factory import ProductionStopCaseFactory
from production_child.offline_case import OfflineStopCase
from production_child.offline_preparation import OfflineStopPreparation
from serialization.json_serializer import JsonSerializer

from testSupport.harness.session.live_session_artifact_directory_creator import (
    LiveSessionArtifactDirectoryCreator,
)
from testSupport.harness.session.live_session_artifact_scope import (
    LiveSessionArtifactScope,
)

"""
solid-name: OfflineStopCaseFactory
solid-category: unit-test
solid-description: Constructs credential-free production-child stopping scenarios.
"""


class OfflineStopCaseFactory:
    def make(self, assertions: unittest.TestCase, plugin: Path) -> OfflineStopCase:
        artifacts = LiveSessionArtifactDirectoryCreator().create(
            plugin,
            "codex",
            LiveSessionArtifactScope(domain="stop", scenario="loopback-provider"),
        )
        request, environment = LoopbackTransportPreparation(
            plugin,
            plugin / "testSupport/integration-tests/mcp/codex_tool_output/fixtures",
            JsonLoader(),
            JsonSerializer(),
        ).prepare(artifacts, DEFAULT_TOOL_OUTPUT_TOKEN_LIMIT)
        context = patch.dict(
            os.environ,
            {
                "HOME": environment["HOME"],
                "CODEX_HOME": environment["CODEX_HOME"],
                "CLAUDE_PROJECT_DIR": str(request.project_root),
                "OPENAI_API_KEY": "",
            },
        )
        context.start()
        assertions.addCleanup(context.stop)
        (request.project_root / ".git").mkdir()
        request = replace(
            request,
            mcp_config=McpConfigBuilder(
                plugin, McpConfigProfile.GATE_FLOW, JsonSerializer()
            ).build(),
            allowed_tools="mcp__solid-coder-flow-engine__flow_next",
            timeout=60,
            artifact_scope=LiveSessionArtifactScope(
                domain="stop", scenario="production-loopback"
            ),
        )
        return OfflineStopCase(
            ProductionStopCaseFactory().make(assertions, plugin, request.project_root),
            request,
            OfflineStopPreparation(
                Path(environment["CODEX_HOME"]) / "models_cache.json", environment
            ),
            artifacts,
        )
