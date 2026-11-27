"""Exercises review session context from MCP configuration through submission."""

import json
import os
import tomllib
from unittest.mock import patch

from health.codex.codex_mcp_config_argument_builder_factory import (
    CodexMcpConfigArgumentBuilderFactory,
)
from mcp_config_builder import McpConfigBuilder
from mcp_config_profile import McpConfigProfile
from scoring.config_merger import ConfigMerger
from serialization.json_serializer import JsonSerializer
from submission_context_fixture import SubmissionContextFixture
from submission_fixtures import REFS_ROOT, make_schema_srp_partial

"""
solid-name: TestHealthSubmissionLaunchContext
solid-category: unit-test
solid-description: Verifies isolated health launch configuration enforces submission context independently of parent environment inheritance.
"""


class TestHealthSubmissionLaunchContext(SubmissionContextFixture):
    def test_health_launch_context_reaches_submission_boundary(self):
        configuration = McpConfigBuilder(
            REFS_ROOT.parent, McpConfigProfile.LEGACY_HEALTH, JsonSerializer()
        ).build()
        declared_environment = json.loads(configuration)["mcpServers"]["pipeline"].get(
            "env", {}
        )
        self.assertEqual(
            declared_environment.get("SOLID_CODER_SESSION_TYPE"), "health_check"
        )
        arguments = (
            CodexMcpConfigArgumentBuilderFactory()
            .make()
            .build(configuration, allowed_tools="mcp__pipeline__submit_batch_findings")
        )
        settings = {}
        merger = ConfigMerger()
        for argument in arguments[1::2]:
            settings = merger.merge(settings, tomllib.loads(argument))
        server_environment = settings["mcp_servers"]["pipeline"].get("env", {})
        self.assertEqual(server_environment, declared_environment)
        with patch.dict(os.environ, {"SOLID_CODER_SESSION_TYPE": "normal"}):
            submit = self.submitter(server_environment["SOLID_CODER_SESSION_TYPE"])
            wrong = self.root / "health-wrong"
            response = submit(str(wrong), {"SRP": make_schema_srp_partial()})
        self.assertEqual(response.get("error"), "invalid_hook_context")
        self.assertFalse(wrong.exists())
