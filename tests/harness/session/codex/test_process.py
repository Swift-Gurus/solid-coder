"""Verifies isolated session component behavior offline."""

import tempfile
from pathlib import Path
from subprocess import CompletedProcess
from unittest.mock import patch

from testSupport.harness.session.codex.fixture import CodexSessionFixture
from testSupport.harness.session.codex_live_session_runner_factory import (
    CodexLiveSessionRunnerFactory,
)

"""
solid-name: TestCodexSessionProcess
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Verifies session command registration and isolated process environment.
"""


class TestCodexSessionProcess(CodexSessionFixture):
    def test_execute_uses_installed_plugin_registration_without_overrides(self) -> None:
        completed = CompletedProcess(
            args=["codex"],
            returncode=0,
            stdout='{"type":"thread.started","thread_id":"codex-child"}\n',
            stderr="",
        )
        with tempfile.TemporaryDirectory() as directory:
            artifact_directory = Path(directory)
            result_path = artifact_directory / "last-message.txt"
            with patch(
                "testSupport.harness.session.codex_live_session_runner_factory.subprocess.run",
                return_value=completed,
            ) as process:
                CodexLiveSessionRunnerFactory().make_components().execution.execute(
                    self.request,
                    {},
                    result_path,
                    artifact_directory,
                )

        command = process.call_args.args[0]
        self.assertFalse(any("mcp_servers." in argument for argument in command))
        environment = process.call_args.kwargs["env"]
        self.assertNotIn("CLAUDE_PROJECT_DIR", environment)
        self.assertEqual(
            environment["RUST_LOG"],
            "warn,codex_mcp=debug,codex_mcp_extension=debug,"
            "codex_core::mcp_tool_exposure=debug",
        )
