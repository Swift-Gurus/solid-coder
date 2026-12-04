"""Reproduces missing Codex review tool selection, routing and per-tool budgets."""

from unittest.mock import MagicMock, patch

import pytest
from health.hc_runner_factory import select_strategy  # noqa: F401 — initializes existing health-module import paths.

# isort: split
# Retain bootstrap before compatibility imports.

import workflow_health_checker_factory
from code_health_check_request import CodeHealthCheckRequest
from native_flow_continuation_instruction_builder import (
    NativeFlowContinuationInstructionBuilder,
)

pytest_plugins = ["health.llm.codex_policy_fixture"]

"""
solid-name: test_existing_factory_selection_reaches_codex_child
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Verifies actual factory MCP selections survive translation to the launched child without exposing native tool names as MCP tools.
"""


@pytest.mark.parametrize("mode", ["legacy", "workflow"])
def test_existing_factory_selection_reaches_codex_child(launch_codex_policy, mode):
    case = launch_codex_policy(mode)
    expected = {
        token for token in case.selected.split(",") if token.startswith("mcp__")
    }
    actual = set()
    for server in case.servers:
        settings = case.settings["mcp_servers"][server]
        assert "enabled_tools" in settings, (
            f"Child received no tool allowlist for {server}"
        )
        assert "Read" not in settings["enabled_tools"]
        actual.update(f"mcp__{server}__{tool}" for tool in settings["enabled_tools"])
    assert actual == expected


"""
solid-name: test_selected_mcp_namespaces_are_direct_in_child
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Verifies selected server namespaces reach the child as direct-routing settings rather than relying on a disabled wrapper feature flag.
"""


@pytest.mark.parametrize("mode", ["legacy", "workflow"])
def test_selected_mcp_namespaces_are_direct_in_child(launch_codex_policy, mode):
    case = launch_codex_policy(mode)
    expected = {f"mcp__{server.replace('-', '_')}" for server in case.servers}
    actual = (
        case.settings.get("features", {})
        .get("code_mode", {})
        .get("direct_only_tool_namespaces", [])
    )
    assert set(actual) == expected


"""
solid-name: test_configured_budget_reaches_each_selected_mcp_tool
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Verifies a nondefault TOML budget reaches both the global setting and every selected MCP tool in the child process.
"""


@pytest.mark.parametrize("mode", ["legacy", "workflow"])
def test_configured_budget_reaches_each_selected_mcp_tool(launch_codex_policy, mode):
    case = launch_codex_policy(mode)
    assert (
        case.settings["tool_output_token_limit"]
        == case.config.llm.tool_output_token_limit
    )
    for token in case.selected.split(","):
        if token.startswith("mcp__"):
            _, server, tool = token.split("__")
            tools = case.settings["mcp_servers"][server].get("tools", {})
            assert tool in tools, f"Child received no per-tool budget for {token}"
            assert (
                tools[tool]["output_token_limit"]
                == case.config.llm.tool_output_token_limit
            )


"""
solid-name: test_explicit_selection_closes_an_unselected_server
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Verifies narrowing an existing selection cannot leave another configured server unrestricted.
"""


def test_explicit_selection_closes_an_unselected_server(launch_codex_policy):
    baseline = launch_codex_policy("legacy")
    selection = ",".join(
        token
        for token in baseline.selected.split(",")
        if not token.startswith("mcp__docs__")
    )
    case = launch_codex_policy("legacy", selection=selection)
    assert case.settings["mcp_servers"]["docs"].get("enabled_tools") == []


"""
solid-name: test_normalized_server_alias_reaches_existing_server
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Verifies a native Codex namespace alias selects the existing hyphenated MCP server.
"""


def test_normalized_server_alias_reaches_existing_server(launch_codex_policy):
    case = launch_codex_policy(selection="mcp__solid_coder_flow_engine__flow_next")
    assert case.settings["mcp_servers"]["solid-coder-flow-engine"]["enabled_tools"] == [
        "flow_next"
    ]


"""
solid-name: test_native_only_selection_closes_configured_servers
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Verifies an explicit native-tool selection cannot leave MCP servers unrestricted.
"""


def test_native_only_selection_closes_configured_servers(launch_codex_policy):
    case = launch_codex_policy(selection="Read")
    assert (
        case.settings["mcp_servers"]["solid-coder-flow-engine"]["enabled_tools"] == []
    )
    assert case.settings["features"]["code_mode"]["direct_only_tool_namespaces"] == []


"""
solid-name: test_unspecified_selection_preserves_existing_server_exposure
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Verifies existing callers without an explicit selection retain their configured server registration.
"""


def test_unspecified_selection_preserves_existing_server_exposure(launch_codex_policy):
    case = launch_codex_policy(selection="")
    server = case.settings["mcp_servers"]["solid-coder-flow-engine"]
    assert server["required"] is True
    assert "enabled_tools" not in server
    assert "direct_only_tool_namespaces" not in case.settings["features"]["code_mode"]


"""
solid-name: test_invalid_selector_is_rejected_before_launch
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Verifies malformed tools and unconfigured lookalike server aliases cannot broaden child-session exposure.
"""


@pytest.mark.parametrize(
    "selection",
    [
        "mcp__solid-coder-flow-engine__*",
        "mcp__solid-coder-flow-engine__",
        "mcp__solid?coder-flow-engine__flow_next",
    ],
)
def test_invalid_selector_is_rejected_before_launch(launch_codex_policy, selection):
    with patch("process.subprocess.subprocess_adapter.subprocess.run") as process:
        with pytest.raises(ValueError, match="Malformed|unknown|unconfigured"):
            launch_codex_policy(selection=selection)
        process.assert_not_called()


"""
solid-name: test_invalid_server_selection_is_rejected_before_launch
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Verifies unknown or ambiguous MCP server selections fail before a child process starts.
"""


@pytest.mark.parametrize(
    "colliding", [False, True], ids=["unknown-server", "ambiguous-server"]
)
def test_invalid_server_selection_is_rejected_before_launch(
    launch_codex_policy, colliding
):
    selection = (
        "mcp__solid_coder_flow_engine__flow_next"
        if colliding
        else "mcp__unconfigured__flow_next"
    )
    import subprocess

    with patch(
        "process.subprocess.subprocess_adapter.subprocess.run", wraps=subprocess.run
    ) as process:
        with pytest.raises(ValueError, match="unknown|configured|ambiguous|collision"):
            launch_codex_policy(selection=selection, colliding_server=colliding)
        process.assert_not_called()


"""
solid-name: test_codex_gate_receives_native_continuation_guidance
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Verifies the constructed Codex gate prompt is compatible with direct MCP continuation and retains its isolated run identity.
"""


def test_codex_gate_receives_native_continuation_guidance(launch_codex_policy):
    case = launch_codex_policy()
    module = workflow_health_checker_factory
    with (
        patch.object(module, "FlowRunOrchestratorFactory"),
        patch.object(module, "SourceOperationRegistrationsFactory"),
        patch.object(module, "ReviewOperationRegistrationsFactory"),
        patch.object(module, "WorkflowHealthChecker") as checker,
    ):
        factory = module.WorkflowHealthCheckerFactory(
            plugin_root=case.root,
            project_root=case.root,
            config=case.config,
            strategy=MagicMock(),
            mcp_config="{}",
        )
        factory.make(
            CodeHealthCheckRequest(
                content="struct Example {}",
                path=str(case.root / "Example.swift"),
                language="Swift",
                parent_session_id="parent",
                cwd=str(case.root),
            )
        )
    prompt = checker.call_args.kwargs["prompt_builder"].build(
        content="struct Example {}",
        path="Example.swift",
        parent_session_id="parent",
        run_id="isolated-run",
        first_step="Classify the supplied source.",
    )
    assert NativeFlowContinuationInstructionBuilder().build("isolated-run") in prompt
    assert "MCP server or transport failure" in prompt
    assert 'report run_id="isolated-run" and end the review immediately' in prompt
    assert "flow_next returns a validation rejection" in prompt
    assert "invalid MCP arguments" in prompt
    assert "functions.exec" not in prompt
