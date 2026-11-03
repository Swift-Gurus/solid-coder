"""Verifies real Codex tool routing against a local scripted provider only."""

import json
import re

import pytest

from testSupport.harness.session.command_fixture import codex_effective_configuration

pytest_plugins = ["codex_tool_output.case_fixture"]


@pytest.mark.parametrize("launcher", ["gate", "shared"])
def test_direct_mcp_retains_payload_lost_by_wrapped_control(codex_transport, launcher):
    wrapped = codex_transport(launcher, wrapped=True)
    direct = codex_transport(launcher)
    expected_rows = {f"row-{index:04d}" for index in range(3000)}
    assert direct.metadata_hash == wrapped.metadata_hash
    assert (
        direct.requests[0]["model"] == wrapped.requests[0]["model"] == "gpt-5.6-terra"
    )
    namespace = next(
        item for item in direct.definitions if item.get("name") == "mcp__probe_flow"
    )
    assert [tool["name"] for tool in namespace["tools"]] == ["flow_next"]
    assert "unused_probe" not in json.dumps(direct.definitions)
    assert "unused_probe" not in json.dumps(wrapped.definitions)
    assert direct.calls == wrapped.calls == ["flow_next"]
    payload = json.loads((direct.artifacts / "payload.json").read_text())["payload"]
    assert any(payload in part.get("text", "") for part in json.loads(direct.output))
    assert set(re.findall(r"row-\d{4}", direct.output)) == expected_rows
    assert "truncated" not in direct.output.lower()
    assert "truncated output" in wrapped.output.lower()
    assert len(set(re.findall(r"row-\d{4}", wrapped.output))) < len(expected_rows)
    for sentinel in ["BEGIN_SENTINEL", "MIDDLE_SENTINEL", "END_SENTINEL"]:
        assert sentinel in direct.output
    assert "BEGIN_SENTINEL" in wrapped.output
    assert "END_SENTINEL" in wrapped.output
    assert "MIDDLE_SENTINEL" not in wrapped.output
    call = next(
        item
        for item in wrapped.requests[1]["input"]
        if item.get("type") == "custom_tool_call"
    )
    assert call["namespace"] == "functions" and call["name"] == "exec"
    assert "@exec" not in call["input"]


def test_nondefault_per_tool_budget_controls_real_retention(codex_transport):
    high = codex_transport("shared", limit=65536, global_limit=2048)
    low = codex_transport("shared", limit=2048, global_limit=65536)
    assert high.metadata_hash == low.metadata_hash
    assert len(set(re.findall(r"row-\d{4}", high.output))) == 3000
    assert "MIDDLE_SENTINEL" in high.output
    assert "truncated" not in high.output.lower()
    assert len(set(re.findall(r"row-\d{4}", low.output))) < 3000
    assert "MIDDLE_SENTINEL" not in low.output
    assert "truncated" in low.output.lower()
    for run, per_tool, global_limit in [(high, 65536, 2048), (low, 2048, 65536)]:
        settings = codex_effective_configuration(run.command, {})
        assert settings["tool_output_token_limit"] == global_limit
        assert (
            settings["mcp_servers"]["probe-flow"]["tools"]["flow_next"][
                "output_token_limit"
            ]
            == per_tool
        )
