"""Verifies lifecycle fencing at immediate-owner and descendant boundaries."""

import sys
from pathlib import Path

import pytest
from harness.delegation.delegation_journal_factory import DelegationJournalFactory
from harness.delegation.delegation_owner_closure import DelegationOwnerClosure
from harness.run.event_replayer import EventParser
from parallel_delegation.nested_delegation_lifecycle_fixture import (
    NestedDelegationLifecycleFixture,
)

from testSupport.harness.workflow.event_reader import FlowRunEventReader

_REPOSITORY = Path(__file__).resolve().parents[4]
sys.path.insert(
    0, str(_REPOSITORY / "testSupport" / "integration-tests" / "hooks" / "stop")
)
from stop_process_client import StopProcessClient

"""
solid-name: TestDelegationLifecycle
solid-category: integration-test
solid-spec: [SPEC-080]
solid-description: Verifies parent deadline and cancellation fencing, receipt of lease failures, and descendant Stop ownership.
"""


class TestDelegationLifecycle:
    @pytest.fixture(autouse=True)
    def prepare(self, tmp_path, isolated_delegation_home):
        self.case = NestedDelegationLifecycleFixture(tmp_path / "project")
        self.journal = DelegationJournalFactory().make(self.case.clock)

    def test_stop_blocks_both_ancestor_owners_while_grandchild_runs(self):
        outer, coordinator, _, _ = self.case.start()
        stop = StopProcessClient(self.case.project.root, _REPOSITORY)

        decisions = [
            stop.stop(outer, repeated=True),
            stop.stop(coordinator, repeated=True),
        ]

        assert all(decision.get("decision") == "block" for decision in decisions)

    @pytest.mark.parametrize("expected", ["cancelled", "timed_out"])
    def test_owner_closure_fences_late_descendant_results(self, expected):
        outer, coordinator, grandchild, late = self.case.start()
        if expected == "timed_out":
            self.case.clock.advance(901)
        else:
            self.journal.closures.close_owner(
                self.case.root, outer, DelegationOwnerClosure("cancelled", "Cancelled")
            )

        closed = self.case.outer.next(outer)
        stale = self.case.grandchild.next(grandchild, late)
        descendants = self.journal.records.owned_by(self.case.root, coordinator)

        assert closed["status"] == expected
        assert stale["status"] == expected
        assert {record.attempt.status for record in descendants} == {"cancelled"}
        assert all(record.attempt.result is None for record in descendants)

    def test_owner_deadline_prevents_first_admission(self):
        outer = self.case.outer.call(
            "flow_start", {"flow": "acceptance-review-outer", "isolated": True}
        )
        self.case.clock.advance(901)

        closed = self.case.outer.next(
            outer["run_id"], {outer["steps"][0]["instance_id"]: {"ready": True}}
        )

        assert closed["status"] == "timed_out"
        assert self.journal.records.owned_by(self.case.root, outer["run_id"]) == []

    def test_expired_coordinator_loses_its_tree_before_retry_is_offered(self):
        outer, _, grandchild, late = self.case.start()
        original = self.journal.records.owned_by(self.case.root, outer)[0]
        self.case.clock.advance(301)

        ready = self.case.outer.next(outer)
        stale = self.case.grandchild.next(grandchild, late)
        records = self.journal.histories.history(self.case.root, outer)

        assert (
            ready["delegations"][0]["arguments"]["delegation_id"]
            != original.attempt.delegation_id
        )
        assert (
            records[0].attempt.failure == "Child workflow exceeded its execution lease"
        )
        assert (
            records[1].assignment.assignment_id == records[0].assignment.assignment_id
        )
        assert stale["status"] == "cancelled"
        events = FlowRunEventReader(EventParser()).read(
            self.case.project.runs / outer / "events.jsonl"
        )
        assert not any(event["event"] == "delegation_accepted" for event in events)
