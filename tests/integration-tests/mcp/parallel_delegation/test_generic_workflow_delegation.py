"""Exercises discovery and fanout of two new workflows through registered MCP tools."""

from concurrent.futures import ThreadPoolExecutor

import pytest
from harness.run.event_replayer import EventParser
from parallel_delegation.controlled_session_worker import (
    ControlledDelegationSessionWorker,
)
from parallel_delegation.delegation_start_assertions import DelegationStartAssertions
from parallel_delegation.generic_batch_fixture import GenericDelegationBatchFixture
from parallel_delegation.generic_delegation_acknowledgement import (
    GenericDelegationAcknowledgement,
)
from parallel_delegation.generic_delegation_bindings import GenericDelegationBindings
from parallel_delegation.generic_delegation_inline import GenericDelegationInline
from parallel_delegation.generic_delegation_join import GenericDelegationJoin
from parallel_delegation.generic_delegation_offers import GenericDelegationOffers
from parallel_delegation.generic_delegation_records import GenericDelegationRecords
from parallel_delegation.mcp_endpoint import DelegationMcpEndpoint
from parallel_delegation.waiting_assertions import DelegationWaitingAssertions

from testSupport.harness.workflow.event_reader import FlowRunEventReader

"""
solid-name: TestGenericWorkflowDelegation
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies that new workflows with distinct outputs can share a delegation group.
"""


@pytest.mark.usefixtures("isolated_delegation_home")
class TestGenericWorkflowDelegation:
    @pytest.fixture(autouse=True)
    def setup_assertions(self):
        self.acknowledgement = GenericDelegationAcknowledgement()
        check_start = DelegationStartAssertions().check
        self.offers = GenericDelegationOffers(check_start)
        self.bindings = GenericDelegationBindings(check_start)
        self.records = GenericDelegationRecords(FlowRunEventReader(EventParser()).read)
        self.join = GenericDelegationJoin(DelegationWaitingAssertions(), self.records)
        self.inline = GenericDelegationInline(self.records)

    @pytest.mark.parametrize("mode", ["inline", "session", "subagent"])
    def test_new_workflows_with_distinct_outputs_can_share_a_group(
        self, tmp_path, request, mode
    ):
        batch = GenericDelegationBatchFixture(tmp_path, mode=mode)
        worker = ControlledDelegationSessionWorker(batch.project, batch.finish_child)
        request.addfinalizer(worker.close)
        parent = DelegationMcpEndpoint(batch.project, "invoice-batch", worker)
        started = parent.call("flow_start", {"flow": "invoice-batch", "isolated": True})
        assert [step["step_id"] for step in started["steps"]] == ["prepare_batch"]
        run_id = started["run_id"]
        if mode == "inline":
            self.inline.assert_inline_batch(parent, run_id, started, batch)
            assert worker.calls == []
            return

        if mode == "subagent":
            ready = parent.next(run_id, batch.submissions(started))
            self.acknowledgement.check(ready)
            children = self.offers.start_subagents(batch, ready)
            self.bindings.assert_children(batch, run_id, children)
            self.join.drive_join(
                parent, run_id, ready, batch, children, batch.finish_child
            )
            assert worker.calls == []
            self.records.assert_child_outputs(batch, run_id, children)
            return

        with ThreadPoolExecutor(max_workers=1) as executor:
            try:
                ready = executor.submit(
                    parent.next, run_id, batch.submissions(started)
                ).result(timeout=5)
                self.acknowledgement.check(ready)
                assert not ready.get("delegations")
                children = {
                    child.call["arguments"]["flow"]: child
                    for child in (worker.arrived.get(timeout=5) for _ in range(2))
                }
                self.bindings.assert_children(batch, run_id, children)

                def complete_session(child):
                    worker.release(child)
                    assert worker.finished.get(timeout=5) == child.delegation_id

                self.join.drive_join(
                    parent, run_id, ready, batch, children, complete_session
                )
            finally:
                worker.close()

        assert worker.peak_active == 2
        assert len(worker.calls) == 2
        self.records.assert_child_outputs(batch, run_id, children)
