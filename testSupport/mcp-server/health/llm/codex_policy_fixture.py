"""Exercises existing review selections through offline child-process launches."""

import json
import tomllib
from types import SimpleNamespace

import pytest
from health.hc_runner_factory import select_strategy

# isort: split
# Existing health import initializes compatibility module paths.

import hc_checker_factory
import workflow_health_checker_factory
from health.config.mcp_config_builder import McpConfigBuilder
from health.config.solid_coder_config_loader import SolidCoderConfigLoader
from mcp_config_profile import McpConfigProfile
from scoring.config_merger import ConfigMerger
from serialization.json_serializer import JsonSerializer

pytest_plugins = ["health.llm.review_client_fixture"]

"""
solid-name: launch_codex_policy
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Captures effective child-session settings using actual review selections and isolated offline clients.
"""


@pytest.fixture
def launch_codex_policy(review_clients):
    def launch(mode="workflow", *, selection=None, colliding_server=False):
        (review_clients / ".solid-coder/config.toml").write_text(
            f'[feature_flags]\nhealth_check_mode = "{mode}"\n'
            '[llm]\nbackend = "codex"\nmodel = "offline-fixture"\n'
            "tool_output_token_limit = 32768\n",
            encoding="utf-8",
        )
        config = SolidCoderConfigLoader().load(review_clients)
        factory = (
            hc_checker_factory if mode == "legacy" else workflow_health_checker_factory
        )
        selected = factory._ALLOWED_TOOLS if selection is None else selection
        profile = (
            McpConfigProfile.LEGACY_HEALTH
            if mode == "legacy"
            else McpConfigProfile.GATE_FLOW
        )
        servers = json.loads(
            McpConfigBuilder(review_clients, profile, JsonSerializer()).build()
        )
        if colliding_server:
            servers["mcpServers"]["solid_coder_flow_engine"] = dict(
                servers["mcpServers"]["solid-coder-flow-engine"]
            )
        runner = select_strategy(config_loader=lambda: config).make_runner(
            mcp_config=json.dumps(servers),
            allowed_tools=selected,
            cwd=str(review_clients),
        )
        received = json.loads(runner.run("Offline launch policy check", timeout=10))
        settings = {}
        arguments = received["arguments"]
        merger = ConfigMerger()
        for index, argument in enumerate(arguments[:-1]):
            if argument == "-c":
                settings = merger.merge(settings, tomllib.loads(arguments[index + 1]))
        return SimpleNamespace(
            root=review_clients,
            config=config,
            factory=factory,
            selected=selected,
            servers=servers["mcpServers"],
            arguments=arguments,
            settings=settings,
        )

    return launch
