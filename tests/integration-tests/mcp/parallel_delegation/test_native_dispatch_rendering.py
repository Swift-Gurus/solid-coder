"""Verifies client-visible workflow initialization and first-frontier rendering."""

import json
import re

import pytest
from parallel_delegation.initial_native_frontier_fixture import (
    InitialNativeFrontierFixture,
)

"""
solid-name: TestNativeDispatchRendering
solid-category: integration-test
solid-spec: [SPEC-080]
solid-description: Verifies that production MCP clients receive native offers alongside ordinary flat and human-readable workflow instructions.
"""


class TestNativeDispatchRendering:
    @pytest.fixture(autouse=True)
    def isolated(self, tmp_path, monkeypatch):
        monkeypatch.setenv("HOME", str(tmp_path / "home"))
        monkeypatch.delenv("CLAUDE_PROJECT_DIR", raising=False)
        monkeypatch.delenv("CLAUDE_CODE_SESSION_ID", raising=False)

    def test_structured_flat_frontier_provides_a_sibling_start_call(self, tmp_path):
        fixture = InitialNativeFrontierFixture(tmp_path / "project", plain=False)

        response = json.loads(fixture.start())

        assert "Work on the parent independently." in response["instructions"]
        assert "delegation_id" not in response["instructions"]
        assert len(response["delegations"]) == 1
        offer = response["delegations"][0]
        assert offer["tool"] == "flow_start"
        assert set(offer["arguments"]) == {"flow", "isolated", "delegation_id"}
        assert offer["arguments"]["isolated"] is True

    def test_text_frontier_explains_concurrent_native_calls_and_wait(self, tmp_path):
        fixture = InitialNativeFrontierFixture(tmp_path / "project", plain=True)

        instruction = fixture.start()
        initialization = fixture.initialization_instructions()

        assert "Work on the parent independently." in instruction
        assert "Launch one native subagent" in instruction
        assert "delegation_failures" in instruction
        assert re.search(r'"delegation_id": "[a-f0-9]{32}"', instruction)
        assert "flow_next without outputs" in initialization
