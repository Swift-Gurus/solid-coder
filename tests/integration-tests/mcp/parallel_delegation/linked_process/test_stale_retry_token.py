"""Verifies the durable linked-child protocol across production MCP processes."""

import pytest
from harness.delegation.delegation_journal_factory import DelegationJournalFactory
from parallel_delegation.linked_delegation_case_factory import (
    LinkedDelegationCaseFactory,
)
from parallel_delegation.linked_flow_process import LinkedFlowProcess
from parallel_delegation.linked_process_environment import isolated_linked_processes

"""
solid-name: TestStaleLinkedRetryToken
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies that retry generation changes fence stale linked tokens.
"""


@pytest.mark.usefixtures(isolated_linked_processes.__name__)
class TestStaleLinkedRetryToken:
    def test_failed_queued_attempt_replays_audit_and_fences_its_old_token(
        self, tmp_path
    ):
        case = LinkedDelegationCaseFactory().make(tmp_path / "project", isolated=True)
        parent_id, offers = case.execution.admit()
        old = offers[0]
        journal = DelegationJournalFactory().make()
        token = old["delegation_id"]
        reason = "worker unavailable before start"
        assert journal.failures.failed(case.root, token, reason)
        renewed = journal.retries.retry(case.root, token)
        assert renewed is not None

        case.parent.call("flow_next", {"run_id": parent_id})
        worker = LinkedFlowProcess(case.project.root, "retry-worker")
        rejected = worker.exchange("flow_start", old)
        accepted = worker.call(
            "flow_start", {**old, "delegation_id": renewed.attempt.delegation_id}
        )

        assert rejected["result"]["isError"]
        assert renewed.assignment.assignment_id == token
        events = case.events.read(case.locations.parent_dir(parent_id) / "events.jsonl")
        assert [
            event["reason"] for event in events if event["event"] == "delegation_failed"
        ] == [reason]
        retry_log = (
            case.locations.parent_dir(parent_id)
            / "logs/delegate"
            / token
            / "attempts"
            / renewed.attempt.delegation_id
        )
        assert (retry_log / "workflow.yaml").exists()
        assert accepted["run_id"] == renewed.attempt.child_run_id
