"""Checks Codex review launch configuration without inference."""

import json

from health.config.solid_coder_config import SolidCoderConfig
from health.hc_runner_factory import select_strategy

from testSupport.harness.session.command_fixture import codex_effective_configuration

pytest_plugins = ["health.llm.review_client_fixture"]


import shlex
import sys
from pathlib import Path

"""
solid-name: TestCodexWorkflowStopLaunch
solid-category: unit-test
solid-description: Verifies isolated workflow Stop launch configuration.
"""


class TestCodexWorkflowStopLaunch:
    def test_workflow_child_registers_bound_stop(self, review_clients):
        config = SolidCoderConfig.model_validate(
            {"llm": {"backend": "codex", "model": "offline-fixture"}}
        )
        strategy = select_strategy(config_loader=lambda: config)
        runner = strategy.make_workflow_runner(
            run_id="isolated-review-run",
            mcp_config=json.dumps(
                {
                    "mcpServers": {
                        "solid-coder-flow-engine": {
                            "command": sys.executable,
                            "args": [
                                str(
                                    Path(__file__).resolve().parents[4]
                                    / "mcp-server/flow_engine/server.py"
                                )
                            ],
                        }
                    }
                }
            ),
            allowed_tools="Read,mcp__solid-coder-flow-engine__flow_next",
            cwd=str(review_clients),
        )

        received = json.loads(runner.run("Offline Stop launch check", timeout=10))
        arguments = received["arguments"]
        settings = codex_effective_configuration(arguments, {})
        assert "--ignore-user-config" in arguments
        assert settings["features"]["hooks"] is True
        hooks = settings["hooks"]["Stop"]
        assert len(hooks) == len(hooks[0]["hooks"]) == 1
        hook = hooks[0]["hooks"][0]
        assert shlex.split(hook["command"]) == [
            sys.executable,
            str(Path(__file__).resolve().parents[4] / "mcp-server/hooks/on_stop.py"),
            "--run-id",
            "isolated-review-run",
        ]
        registration = json.loads(
            (Path(__file__).resolve().parents[4] / "hooks/hooks.json").read_text()
        )
        assert (
            hook["timeout"] == registration["hooks"]["Stop"][0]["hooks"][0]["timeout"]
        )
        assert set(settings["hooks"]) == {"Stop"}
