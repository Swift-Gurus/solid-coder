"""Checks restored plugin discovery and selective MCP tool registration."""

import json
from importlib import import_module
from pathlib import Path
from unittest.mock import Mock

import pytest
from tool.formatting.tool_result_formatter import ToolResultFormatter
from tool.handling.tools_call_handler import ToolsCallHandler
from tool.store.handler_store import HandlerStore
from tool.store.tool_metadata_store import ToolMetadataStore
from transport.mcp_server_factory import MCPServerFactory

CodexMcpConfig = import_module(
    "testSupport.mcp-server.runtime.codex_mcp_config"
).CodexMcpConfig

ROOT = Path(__file__).resolve().parents[2]
LEDGER = ROOT / ".claude/docs/legacy-entrypoint-retirement-2026-10-23.json"


@pytest.mark.parametrize(
    "enabled, expected",
    [
        (None, {"kept", "retired"}),
        (frozenset({"kept"}), {"kept"}),
        (frozenset(), set()),
    ],
)
def test_registration_policy_filters_metadata_and_invocation_but_keeps_direct_functions(
    enabled: frozenset[str] | None,
    expected: set[str],
) -> None:
    metadata, handlers = ToolMetadataStore(), HandlerStore()
    server = MCPServerFactory(metadata=metadata, handlers=handlers).build(
        "policy", enabled_tools=enabled
    )
    functions = {}
    schema, meta = {"type": "object"}, {"test": True}
    for name in ("kept", "retired"):
        function = Mock(return_value=42)
        decorated = server.tool(
            name=name, description=name, input_schema=schema, meta=meta
        )(function)
        assert decorated is function
        functions[name] = decorated

    assert {tool["name"] for tool in metadata.list_all()} == expected
    for tool in metadata.list_all():
        assert tool["inputSchema"] == schema
        assert tool["_meta"] == meta
    caller = ToolsCallHandler(handlers, ToolResultFormatter())
    for name, function in functions.items():
        if name not in expected:
            with pytest.raises(LookupError, match="Unknown tool"):
                caller.handle(name, {}, None)
            function.assert_not_called()
        else:
            assert caller.handle(name, {}, None)["content"]
            function.assert_called_once_with()
        # CLI/internal calls still work even when no MCP registration exists.
        assert function() == 42


def test_both_hosts_register_the_specs_server() -> None:
    checkout = CodexMcpConfig(ROOT).load()["mcpServers"]
    claude = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())["mcpServers"]
    assert set(claude) == {"apple-build", "docs", "flow-engine", "pipeline", "specs"}
    assert set(checkout) == {f"solid-coder-{name}" for name in claude}
    assert checkout["solid-coder-specs"]["args"] == [
        "mcp-server/runtime/run-python.sh",
        "mcp-server/specs/server.py",
    ]
    assert claude["specs"]["args"] == [
        "${CLAUDE_PLUGIN_ROOT}/mcp-server/runtime/run-python.sh",
        "mcp-server/specs/server.py",
    ]


def test_previously_archived_skills_and_agents_are_discoverable() -> None:
    ledger = json.loads(LEDGER.read_text())
    for entry in ledger["archived_entrypoints"]:
        assert (ROOT / entry["original"]).is_file(), entry["original"]
        assert not (ROOT / entry["disabled"]).exists(), entry["disabled"]
    assert (ROOT / ".agents/skills/version-bumper/SKILL.md").is_file()


def test_codex_manifest_advertises_workflows_and_skills() -> None:
    codex = json.loads((ROOT / ".codex-plugin/plugin.json").read_text())
    assert codex["skills"] == "./skills/"
    assert "Run the solid-review workflow" in codex["interface"]["defaultPrompt"]


def test_health_session_allowed_tools_remain_registered() -> None:
    import ast

    ledger = json.loads(LEDGER.read_text())
    for relative in [
        "mcp-server/health/hc_checker_factory.py",
        "mcp-server/health/workflow_health_checker_factory.py",
        "testSupport/harness/principle/apply_flow_invoker.py",
    ]:
        module = ast.parse((ROOT / relative).read_text())
        assignment = next(
            node
            for node in module.body
            if isinstance(node, ast.Assign)
            and any(
                isinstance(target, ast.Name) and target.id == "_ALLOWED_TOOLS"
                for target in node.targets
            )
        )
        for name in ast.literal_eval(assignment.value).split(","):
            if not name.startswith("mcp__"):
                continue
            namespace, tool = name.removeprefix("mcp__").split("__", 1)
            server = (
                "flow_engine" if namespace == "solid-coder-flow-engine" else namespace
            )
            assert tool in ledger["active_mcp_tools"][server], (relative, name)
