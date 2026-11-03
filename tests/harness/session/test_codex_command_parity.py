"""Checks effective runtime settings at both Codex process boundaries."""

import json

import pytest
from defaults.constants import DEFAULT_TOOL_OUTPUT_TOKEN_LIMIT

from testSupport.harness.session.command_fixture import codex_output_budget

pytest_plugins = ["testSupport.harness.session.command_fixture"]


"""
solid-name: test_gate_and_workflow_use_the_same_effective_output_budget
solid-category: unit-test
solid-description: Verifies the gate retains the shared runner output budget despite ignoring persistent user configuration.
"""


def test_gate_and_workflow_use_the_same_effective_output_budget(codex_commands):
    workflow = codex_output_budget(codex_commands.workflow, codex_commands.config)
    gate = codex_output_budget(codex_commands.gate, codex_commands.config)
    assert workflow == DEFAULT_TOOL_OUTPUT_TOKEN_LIMIT
    assert gate == workflow


"""
solid-name: test_gate_explicit_budget_survives_conflicting_user_configuration
solid-category: unit-test
solid-description: Verifies the gate explicitly carries the shared output policy despite ignoring a conflicting persistent configuration.
"""


def test_gate_explicit_budget_survives_conflicting_user_configuration(codex_commands):
    assert (
        codex_output_budget(codex_commands.gate, {"tool_output_token_limit": 1024})
        == DEFAULT_TOOL_OUTPUT_TOKEN_LIMIT
    )


"""
solid-name: test_shared_settings_preserve_registration_isolation
solid-category: unit-test
solid-description: Verifies common runtime settings preserve installed-plugin configuration for the workflow and inline server registration for the gate.
"""


def test_shared_settings_preserve_registration_isolation(codex_commands):
    assert "--ignore-user-config" in codex_commands.gate
    assert "--ignore-user-config" not in codex_commands.workflow
    assert any(
        "mcp_servers.fixture.command=" in argument for argument in codex_commands.gate
    )
    assert not any("mcp_servers." in argument for argument in codex_commands.workflow)
    assert codex_commands.config["plugins"]["solid-coder@solid-coder"]["enabled"]


"""
solid-name: test_standalone_inline_selection_reaches_the_child
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Verifies explicit standalone MCP selection registers servers, closes unselected servers and routes selected tools directly.
"""


def test_standalone_inline_selection_reaches_the_child(codex_commands):
    child = codex_commands.capture(
        mcp_config=json.dumps(
            {
                "mcpServers": {
                    "solid-coder-flow-engine": {
                        "command": "python",
                        "args": ["flow.py"],
                    },
                    "docs": {"command": "python", "args": ["docs.py"]},
                }
            }
        ),
        allowed_tools="Read,mcp__solid_coder_flow_engine__flow_next",
    )
    servers = child.settings.get("mcp_servers", {})
    assert "solid-coder-flow-engine" in servers
    assert servers["solid-coder-flow-engine"]["enabled_tools"] == ["flow_next"]
    assert servers["docs"]["enabled_tools"] == []
    assert child.settings["features"]["code_mode"]["direct_only_tool_namespaces"] == [
        "mcp__solid_coder_flow_engine"
    ]
    assert "--ignore-user-config" not in child.arguments
    assert child.settings["plugins"]["solid-coder@solid-coder"]["enabled"]


"""
solid-name: test_standalone_nondefault_budget_reaches_process_settings
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Verifies a request budget overrides session defaults and reaches selected MCP tools without altering plugin bootstrap.
"""


@pytest.mark.parametrize("inline", [False, True])
def test_standalone_nondefault_budget_reaches_process_settings(codex_commands, inline):
    configuration = (
        json.dumps({"mcpServers": {"fixture": {"command": "python"}}}) if inline else ""
    )
    child = codex_commands.capture(
        mcp_config=configuration,
        allowed_tools="mcp__fixture__review",
        tool_output_token_limit=32768,
    )
    assert child.settings["tool_output_token_limit"] == 32768
    assert child.settings["plugins"]["solid-coder@solid-coder"]["enabled"]
    if inline:
        assert (
            child.settings["mcp_servers"]["fixture"]["tools"]["review"][
                "output_token_limit"
            ]
            == 32768
        )
    else:
        assert "mcp_servers" not in child.settings
        assert "direct_only_tool_namespaces" not in child.settings.get(
            "features", {}
        ).get("code_mode", {})


"""
solid-name: test_standalone_rejects_unknown_explicit_server_before_launch
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Verifies standalone explicit selections fail validation rather than silently launching without their requested tool constraints.
"""


def test_standalone_rejects_unknown_explicit_server_before_launch(codex_commands):
    with pytest.raises(ValueError):
        codex_commands.capture(
            mcp_config=json.dumps({"mcpServers": {"fixture": {"command": "python"}}}),
            allowed_tools="mcp__unknown__review",
        )
