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

    def test_linked_session_enables_only_scoped_native_and_workflow_tools(
        self, review_clients
    ):
        config = SolidCoderConfig.model_validate(
            {"llm": {"backend": "codex", "model": "offline-fixture"}}
        )
        strategy = select_strategy(config_loader=lambda: config)
        runner = strategy.make_linked_runner(
            run_id="linked-workflow",
            mcp_config=json.dumps(
                {
                    "mcpServers": {
                        "solid-coder-flow-engine": {
                            "command": sys.executable,
                            "args": ["flow_engine/server.py"],
                        }
                    }
                }
            ),
            allowed_tools="mcp__solid-coder-flow-engine__flow_start,mcp__solid-coder-flow-engine__flow_next",
            cwd=str(review_clients),
            native_subagent_limit=2,
        )

        received = json.loads(runner.run("Offline scope check", timeout=10))
        arguments = received["arguments"]
        settings = codex_effective_configuration(arguments, {})

        assert arguments[arguments.index("--sandbox") + 1] == "read-only"
        assert "--dangerously-bypass-approvals-and-sandbox" not in arguments
        assert settings["agents"] == {"enabled": True, "max_threads": 2}
        assert settings["features"]["multi_agent"] is True
        assert settings["features"]["shell_tool"] is False
        assert settings["features"]["apps"] is False
        assert settings["features"]["image_generation"] is False
        assert set(settings["mcp_servers"]) == {"solid-coder-flow-engine"}
        assert set(settings["hooks"]) == {"Stop"}
        assert settings["web_search"] == "disabled"
        assert settings["mcp_servers"]["solid-coder-flow-engine"]["enabled_tools"] == [
            "flow_start",
            "flow_next",
        ]
