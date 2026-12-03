"""Verifies client-visible workflow initialization and first-frontier rendering."""

import re

import pytest
from parallel_delegation.initial_native_frontier_fixture_factory import (
    InitialNativeFrontierFixtureFactory,
)
from parallel_delegation.linked_process_environment import isolated_linked_processes

"""
solid-name: TestNativeDispatchTextRendering
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies that native clients receive human-readable instructions for concurrent offers and ordinary work.
"""


@pytest.mark.usefixtures(isolated_linked_processes.__name__)
class TestNativeDispatchTextRendering:
    def test_text_frontier_explains_concurrent_native_calls_and_wait(self, tmp_path):
        fixture = InitialNativeFrontierFixtureFactory().make(
            tmp_path / "project", plain=True
        )

        instruction = fixture.start()
        initialization = fixture.initialization_instructions()

        assert "Work on the parent independently." in instruction
        assert "Launch one native subagent" in instruction
        assert "delegation_failures" in instruction
        assert re.search(r'"delegation_id": "[a-f0-9]{32}"', instruction)
        assert "flow_next without outputs" in initialization
        assert 'fork_turns="none"' in initialization
        assert "self-contained" in initialization
        assert "exact issued flow_start call" in initialization
        assert "returned child run_id" in initialization
        assert "terminal status" in initialization
