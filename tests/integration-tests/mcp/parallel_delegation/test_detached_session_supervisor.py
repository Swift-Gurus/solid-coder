"""Verifies a detached supervisor replenishes worker capacity after the requesting MCP process exits."""

import pytest
from parallel_delegation.detached_session_setup import detached_session
from parallel_delegation.linked_process_environment import isolated_linked_processes

__all__ = ["detached_session"]

"""
solid-name: TestDetachedSessionSupervisor
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies a detached supervisor replenishes worker capacity after the requesting MCP process exits.
"""


@pytest.mark.usefixtures(isolated_linked_processes.__name__)
class TestDetachedSessionSupervisor:
    def test_third_session_starts_after_release_without_another_mcp_request(
        self, detached_session
    ):
        parent, subagents = detached_session.case.execution.admit()

        first = detached_session.progress.wait_for_started(2)
        detached_session.workers.release(next(iter(first)))
        after_release = detached_session.progress.wait_for_started(3)

        assert subagents == []
        assert len(first) == 2
        assert len(after_release - first) == 1
        assert not any(
            event["event"] == "run_completed"
            for event in detached_session.case.events.read(
                detached_session.case.locations.parent_dir(parent) / "events.jsonl"
            )
        )
