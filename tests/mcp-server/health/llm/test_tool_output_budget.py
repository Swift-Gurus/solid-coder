"""Checks TOML output budgets through real offline child-process boundaries."""

import json
import os

import pytest
from defaults.constants import DEFAULT_TOOL_OUTPUT_TOKEN_LIMIT
from health.config.mcp_config_builder import McpConfigBuilder
from health.config.solid_coder_config_loader import SolidCoderConfigLoader
from health.hc_runner_factory import select_strategy
from mcp_config_profile import McpConfigProfile
from serialization.json_serializer import JsonSerializer
from solid_coder_config_error import SolidCoderConfigError

pytest_plugins = ["health.llm.review_client_fixture"]

"""
solid-name: test_toml_budget_reaches_review_child
solid-category: unit-test
solid-description: Verifies configured and default response budgets reach isolated review clients in both gate modes.
"""


@pytest.mark.parametrize("backend", ["claude", "codex"])
@pytest.mark.parametrize("mode", ["legacy", "workflow"])
@pytest.mark.parametrize("budget", [None, 32768])
def test_toml_budget_reaches_review_child(review_clients, backend, mode, budget):
    configured = "" if budget is None else f"tool_output_token_limit = {budget}\n"
    (review_clients / ".solid-coder/config.toml").write_text(
        f'[feature_flags]\nhealth_check_mode = "{mode}"\n'
        f'[llm]\nbackend = "{backend}"\n{configured}',
        encoding="utf-8",
    )
    config = SolidCoderConfigLoader().load(review_clients)
    profile = (
        McpConfigProfile.LEGACY_HEALTH
        if mode == "legacy"
        else McpConfigProfile.GATE_FLOW
    )
    mcp_config = McpConfigBuilder(review_clients, profile, JsonSerializer()).build()
    runner = select_strategy(config_loader=lambda: config).make_runner(
        mcp_config=mcp_config,
        allowed_tools="",
        cwd=str(review_clients),
    )
    received = json.loads(runner.run("offline configuration check", timeout=10))
    expected = DEFAULT_TOOL_OUTPUT_TOKEN_LIMIT if budget is None else budget
    assert received["inherited"] == "preserved"
    assert os.environ["MAX_MCP_OUTPUT_TOKENS"] == "8192"
    if backend == "claude":
        assert received["budget"] == str(expected)
        assert "--bare" in received["arguments"]
        assert (
            received["arguments"][received["arguments"].index("--mcp-config") + 1]
            == mcp_config
        )
    else:
        assert f"tool_output_token_limit={expected}" in received["arguments"]
        assert "features.code_mode.enabled=false" in received["arguments"]
        server = "pipeline" if mode == "legacy" else "solid-coder-flow-engine"
        assert f"mcp_servers.{server}.required=true" in received["arguments"]


"""
solid-name: test_invalid_budget_is_rejected_during_configuration_loading
solid-category: unit-test
solid-description: Verifies an invalid response budget stops configuration loading before session creation.
"""


def test_invalid_budget_is_rejected_during_configuration_loading(review_clients):
    (review_clients / ".solid-coder/config.toml").write_text(
        "[llm]\ntool_output_token_limit = 0\n",
        encoding="utf-8",
    )
    with pytest.raises(SolidCoderConfigError, match="tool_output_token_limit"):
        SolidCoderConfigLoader().load(review_clients)
