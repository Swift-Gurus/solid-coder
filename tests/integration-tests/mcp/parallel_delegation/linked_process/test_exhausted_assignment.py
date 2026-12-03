"""Verifies the durable linked-child protocol across production MCP processes."""

import pytest
from harness.delegation.delegation_journal_factory import DelegationJournalFactory
from parallel_delegation.linked_delegation_exhaustion import LinkedDelegationExhaustion
from parallel_delegation.linked_process_environment import isolated_linked_processes

"""
solid-name: TestLinkedAttemptExhaustion
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies that a failed assignment cannot end its owner's unsettled sibling work.
"""


@pytest.mark.usefixtures(isolated_linked_processes.__name__)
class TestLinkedAttemptExhaustion:
    def test_exhausted_child_keeps_parent_waiting_until_siblings_settle(
        self, acknowledged_linked_case
    ):
        case, parent, offers = acknowledged_linked_case
        reason = "Worker launch failed before claim"

        journal = DelegationJournalFactory().make()
        exhaustion = LinkedDelegationExhaustion(journal.records, journal.failures)
        waiting = exhaustion.exhaust(
            case.root, case.parent.call, parent, offers[0], reason=reason
        )
        case.children.complete_child(offers[1])
        still_waiting = case.parent.call("flow_next", {"run_id": parent})
        case.children.complete_child(offers[2])
        finished = case.parent.call("flow_next", {"run_id": parent})
        reopened = case.parent.call("flow_next", {"run_id": parent})

        assert waiting["wait"]["outstanding"] == 2
        assert still_waiting["wait"]["outstanding"] == 1
        assert finished["status"] == "failed"
        assert finished["steps"] == []
        assert reason in finished["error"]
        assert reopened == finished
