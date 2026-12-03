"""Exercises SPEC-080 through registered MCP tools and persisted runs."""

from concurrent.futures import ThreadPoolExecutor

import pytest
from parallel_delegation.controlled_session_worker import (
    ControlledDelegationSessionWorker,
)
from parallel_delegation.mcp_endpoint import DelegationMcpEndpoint
from parallel_delegation.project_fixture import DelegationProjectFixture
from parallel_delegation.run_audit import DelegationRunAudit

"""
solid-name: TestParallelSessionCapacity
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies parallel worker processes respect their capacity while the owner advances.
"""


@pytest.mark.usefixtures("isolated_delegation_home")
class TestParallelSessionCapacity:
    def test_mcp_launches_sessions_without_blocking_parent_and_limits_overlap(
        self, workflow_harness
    ):
        project = DelegationProjectFixture(
            workflow_harness.root / "sessions", "session"
        )
        worker = ControlledDelegationSessionWorker(
            project.root, lambda child: child.finish(workflow_harness.script)
        )
        parent = DelegationMcpEndpoint(project.root, "parent", worker)
        prepared = workflow_harness.script.preparation(parent)
        parent_id = prepared["run_id"]

        with ThreadPoolExecutor(max_workers=1) as executor:
            try:
                dispatched = executor.submit(
                    workflow_harness.dispatch.submit, parent, prepared, project
                )
                ready = dispatched.result(timeout=5)
                workflow_harness.frontier.assert_independent_step(ready)
                assert not ready.get("delegations")
                first, second = [worker.arrived.get(timeout=5) for _ in range(2)]

                waiting = workflow_harness.driver.submit(parent, parent_id, ready)
                workflow_harness.waiting.check(waiting, len(project.units))
                workflow_harness.polling.assert_poll_preserves_turn(
                    parent,
                    parent_id,
                    len(project.units),
                    DelegationRunAudit(
                        project, parent_id, workflow_harness.read_events
                    ),
                )
                assert worker.finished.empty()

                worker.release(second)
                assert worker.finished.get(timeout=5) == second.delegation_id
                third = worker.arrived.get(timeout=5)
                workflow_harness.waiting.check(parent.next(parent_id), 2)
                worker.release(third)
                assert worker.finished.get(timeout=5) == third.delegation_id
                workflow_harness.waiting.check(parent.next(parent_id), 1)
                worker.release(first)
                assert worker.finished.get(timeout=5) == first.delegation_id
                joined = workflow_harness.join.wait(parent, parent_id)
                expected = workflow_harness.inline.collect(
                    DelegationProjectFixture(
                        workflow_harness.root / "inline-parity", None
                    )
                )
                workflow_harness.outcome.assert_parity(joined, expected)
                finished = workflow_harness.driver.submit(parent, parent_id, joined)
                assert finished["status"] == "done", finished
            finally:
                worker.close()

        children = [first, second, third]
        workflow_harness.offers.assert_start_calls([child.call for child in children])
        audit = DelegationRunAudit(project, parent_id, workflow_harness.read_events)
        audit.assert_bound_work(children)
        assert worker.peak_active == 2
        assert len(set(worker.calls)) == len(worker.calls) == len(project.units)
        audit.assert_completion(children)
