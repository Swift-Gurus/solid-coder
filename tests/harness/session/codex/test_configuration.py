"""Verifies isolated session component behavior offline."""

import tempfile
from pathlib import Path

from defaults.constants import DEFAULT_TOOL_OUTPUT_TOKEN_LIMIT

from testSupport.harness.session.codex.fixture import CodexSessionFixture

"""
solid-name: TestCodexSessionConfiguration
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Verifies isolated session configuration and checkout bootstrap.
"""


class TestCodexSessionConfiguration(CodexSessionFixture):
    def test_generated_config_preserves_complete_flow_tool_responses(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            codex_home = Path(directory)

            self.configuration.write(codex_home, Path("/plugin"))

            config = (codex_home / "config.toml").read_text(encoding="utf-8")
            self.assertIn(
                f"tool_output_token_limit = {DEFAULT_TOOL_OUTPUT_TOKEN_LIMIT}", config
            )

    def test_generated_config_records_checkout_project_context(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            codex_home = Path(directory)

            self.configuration.write(codex_home, Path("/plugin"))

            config = (codex_home / "config.toml").read_text(encoding="utf-8")
            self.assertIn("[[hooks.SessionStart]]", config)
            self.assertIn(
                "/plugin/mcp-server/hooks/on_agent_start.py",
                config,
            )

    def test_generated_config_enables_logs_inside_isolated_home(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            codex_home = Path(directory)

            self.configuration.write(codex_home, Path("/plugin"))

            config = (codex_home / "config.toml").read_text(encoding="utf-8")
            self.assertIn(f'log_dir = "{codex_home / "log"}"', config)
