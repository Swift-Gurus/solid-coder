"""Checks effective runtime settings at both Codex process boundaries."""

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
