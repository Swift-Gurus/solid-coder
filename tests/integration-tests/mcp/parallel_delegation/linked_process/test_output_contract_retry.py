"""Verifies the durable linked-child protocol across production MCP processes."""

import pytest
from parallel_delegation.linked_child_output_contract import LinkedChildOutputContract
from parallel_delegation.linked_process_environment import isolated_linked_processes

"""
solid-name: TestLinkedOutputContractRetry
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies retry selection after rejection of a terminal child output.
"""


@pytest.mark.usefixtures(isolated_linked_processes.__name__)
class TestLinkedOutputContractRetry:
    def test_rejected_terminal_output_retries_only_the_failed_assignment(
        self, acknowledged_linked_case
    ):
        case, parent, offers = acknowledged_linked_case
        case.children.complete_child(offers[0])
        first = case.parent.call("flow_next", {"run_id": parent})
        LinkedChildOutputContract().change_child_output_contract(case.project.root)
        case.children.complete_child(offers[1])

        retried = case.parent.call("flow_next", {"run_id": parent})
        events = case.events.read(case.locations.parent_dir(parent) / "events.jsonl")

        assert first["wait"]["outstanding"] == 2
        assert retried["wait"]["outstanding"] == 2
        assert [
            event["delegation_id"]
            for event in events
            if event["event"] == "delegation_accepted"
        ] == [offers[0]["delegation_id"]]
        assert [
            event["assignment_id"]
            for event in events
            if event["event"] == "delegation_admitted" and event["attempt"] == 2
        ] == [offers[1]["delegation_id"]]
