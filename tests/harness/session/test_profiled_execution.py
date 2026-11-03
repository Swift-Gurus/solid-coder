"""Exercises profile-backed session construction through the actual Codex policy."""

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from health.codex.codex_mcp_config_argument_builder_factory import (
    CodexMcpConfigArgumentBuilderFactory,
)

from testSupport.harness.mcp.mcp_utils import McpConfigProfile
from testSupport.harness.principle.models import ModelProfile
from testSupport.harness.profiles.model_profile_loader import ModelProfileLoader
from testSupport.harness.session.codex_live_session_command_builder import (
    CodexLiveSessionCommandBuilder,
)
from testSupport.harness.session.command_fixture import codex_effective_configuration
from testSupport.harness.session.live_session_artifact_scope import (
    LiveSessionArtifactScope,
)
from testSupport.harness.session.live_session_result import LiveSessionResult
from testSupport.harness.session.live_session_running import LiveSessionRunning
from testSupport.harness.session.profiled.factory import ProfiledLiveSessionFactory

"""
solid-name: TestProfiledLiveSessionExecution
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Verifies selected profile settings and flow tool access reach the session command while profile context is restored.
"""


class TestProfiledLiveSessionExecution(unittest.TestCase):
    def test_profiled_flow_request_reaches_actual_command_policy(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            profile = ModelProfile(
                "fixture",
                root / "profile.toml",
                {
                    "model": "fixture-model",
                    "timeout": 123,
                    "tool_output_token_limit": 32768,
                },
                {},
            )
            expected = LiveSessionResult("child", "completed", root)
            runner = Mock(spec=LiveSessionRunning)
            observed_profiles = []
            runner.run.side_effect = lambda request: (
                observed_profiles.append(
                    os.environ.get("SOLID_CODER_TEST_MODEL_PROFILE")
                )
                or expected
            )
            execute = ProfiledLiveSessionFactory().make(
                root, runner, McpConfigProfile.GATE_FLOW
            )
            with (
                ModelProfileLoader.use_profile(profile),
                patch.dict(
                    os.environ, {"SOLID_CODER_TEST_MODEL_PROFILE": "parent-profile"}
                ),
            ):
                result = execute(
                    "fixture",
                    "Run the workflow.",
                    LiveSessionArtifactScope(domain="runner", scenario="profile"),
                    root,
                    root,
                    "mcp__solid-coder-flow-engine__flow_start,mcp__solid-coder-flow-engine__flow_next",
                )
                self.assertEqual(
                    os.environ["SOLID_CODER_TEST_MODEL_PROFILE"], "parent-profile"
                )
            self.assertIs(result, expected)
            self.assertEqual(observed_profiles, [str(profile.profile_path)])
            request = runner.run.call_args.args[0]
            self.assertEqual(request.model, "fixture-model")
            self.assertEqual(request.timeout, 123)
            command = CodexLiveSessionCommandBuilder(
                CodexMcpConfigArgumentBuilderFactory().make()
            ).build(request, root / "last-message.txt")
            settings = codex_effective_configuration(command, {})
            self.assertEqual(settings["tool_output_token_limit"], 32768)
            server = settings["mcp_servers"]["solid-coder-flow-engine"]
            self.assertCountEqual(server["enabled_tools"], ["flow_start", "flow_next"])
            self.assertEqual(
                server["tools"],
                {
                    "flow_start": {"output_token_limit": 32768},
                    "flow_next": {"output_token_limit": 32768},
                },
            )
            self.assertEqual(
                settings["features"]["code_mode"]["direct_only_tool_namespaces"],
                ["mcp__solid_coder_flow_engine"],
            )
