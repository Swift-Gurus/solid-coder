"""Checks Codex review launch configuration without inference."""

import json

from health.config.solid_coder_config import SolidCoderConfig
from health.hc_runner_factory import select_strategy

from testSupport.harness.session.command_fixture import codex_effective_configuration

pytest_plugins = ["health.llm.review_client_fixture"]


"""
solid-name: TestCodexLegacyStopLaunch
solid-category: unit-test
solid-description: Verifies legacy review launch compatibility.
"""


class TestCodexLegacyStopLaunch:
    def test_legacy_child_does_not_register_a_workflow_stop(self, review_clients):
        config = SolidCoderConfig.model_validate(
            {"llm": {"backend": "codex", "model": "offline-fixture"}}
        )
        runner = select_strategy(config_loader=lambda: config).make_runner(
            mcp_config="{}", allowed_tools="Read", cwd=str(review_clients)
        )

        received = json.loads(runner.run("Offline legacy launch check", timeout=10))

        assert "hooks" not in codex_effective_configuration(received["arguments"], {})
