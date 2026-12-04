"""Verifies the durable linked-child protocol across production MCP processes."""

import pytest
from parallel_delegation.linked_process_environment import isolated_linked_processes

"""
solid-name: TestLinkedTerminalReconciliation
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies idempotent reconciliation of authoritative child results.
"""


@pytest.mark.usefixtures(isolated_linked_processes.__name__)
class TestLinkedTerminalReconciliation:
    def test_restart_reconciles_each_terminal_child_only_once(
        self, acknowledged_linked_case
    ):
        case, parent, offers = acknowledged_linked_case
        for offer in reversed(offers):
            case.children.complete_child(offer)

        first = case.parent.call("flow_next", {"run_id": parent})
        repeated = case.parent.call("flow_next", {"run_id": parent})

        assert first["steps"] == repeated["steps"]
        assert [step["step_id"] for step in first["steps"]] == ["summarize"]
        published = [
            event
            for event in case.events.read(
                case.locations.parent_dir(parent) / "events.jsonl"
            )
            if event["event"] == "delegation_accepted"
        ]
        assert len(published) == len(offers)
        assert len({event["assignment_id"] for event in published}) == len(offers)
