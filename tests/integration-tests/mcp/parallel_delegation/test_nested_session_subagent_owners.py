"""Exercises SPEC-080 through registered MCP tools and persisted runs."""

import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from parallel_delegation.child_workflow import DelegationChildWorkflow
from parallel_delegation.controlled_session_worker import (
    ControlledDelegationSessionWorker,
)
from parallel_delegation.mcp_endpoint import DelegationMcpEndpoint
from parallel_delegation.parallel_child_completion import ParallelChildCompletion
from parallel_delegation.project_fixture import DelegationProjectFixture

_REPOSITORY = Path(__file__).resolve().parents[4]
sys.path.insert(
    0, str(_REPOSITORY / "testSupport" / "integration-tests" / "hooks" / "stop")
)
from stop_process_client import StopProcessClient

pytestmark = pytest.mark.usefixtures("isolated_delegation_home")

"""
solid-name: TestNestedSessionSubagentOwners
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies both owners keep waiting for native grandchildren of a detached coordinator.
"""


class TestNestedSessionSubagentOwners:
    def test_session_coordinator_owns_subagents_and_both_ancestors_wait(
        self, workflow_harness
    ):
        project = DelegationProjectFixture(
            workflow_harness.root / "nested",
            "subagent",
            parallel_group=True,
            nested=True,
        )
        worker = ControlledDelegationSessionWorker(
            project.root, ParallelChildCompletion().verify
        )
        outer = DelegationMcpEndpoint(project.root, "outer", worker)
        authorized = outer.call(
            "flow_start", {"flow": "acceptance-review-outer", "isolated": True}
        )
        outer_id = authorized["run_id"]
        assert [step["step_id"] for step in authorized["steps"]] == ["authorize"]
        step = authorized["steps"][0]
        with ThreadPoolExecutor(max_workers=1) as executor:
            try:
                ready = executor.submit(
                    outer.next, outer_id, {step["instance_id"]: {"ready": True}}
                ).result(timeout=5)
                assert [step["step_id"] for step in ready["steps"]] == ["outer_summary"]
                assert not ready.get("delegations")
                coordinator = worker.arrived.get(timeout=5)
                workflow_harness.offers.assert_start_calls(
                    [coordinator.call], flow="acceptance-review-parent"
                )
                step = ready["steps"][0]
                workflow_harness.waiting.check(
                    outer.next(outer_id, {step["instance_id"]: {"heading": "Report"}}),
                    1,
                )
                launched = workflow_harness.dispatch.submit(
                    coordinator.endpoint, coordinator.started, project
                )
                calls = workflow_harness.frontier.subagent_calls(
                    launched, len(project.units)
                )
                workflow_harness.waiting.check(launched, len(calls))
                stop = StopProcessClient(project.root, _REPOSITORY)
                assert stop.stop(outer_id).get("decision") == "block"
                assert stop.stop(coordinator.run_id).get("decision") == "block"

                for call in calls:
                    endpoint = DelegationMcpEndpoint(
                        project.root, call["arguments"]["delegation_id"]
                    )
                    started = endpoint.call(call["tool"], call["arguments"])
                    DelegationChildWorkflow(endpoint, call, started).finish(
                        workflow_harness.script
                    )
                released = workflow_harness.join.wait(
                    coordinator.endpoint, coordinator.run_id
                )
                workflow_harness.frontier.assert_independent_step(released)
                assert (
                    workflow_harness.driver.submit(
                        coordinator.endpoint, coordinator.run_id, released
                    )["status"]
                    == "done"
                )
                worker.release(coordinator)
                assert worker.finished.get(timeout=5) == coordinator.delegation_id
                final = workflow_harness.join.wait(outer, outer_id)
                assert [step["step_id"] for step in final["steps"]] == ["finalize"]
                step = final["steps"][0]
                assert (
                    outer.next(outer_id, {step["instance_id"]: {"accepted": True}})[
                        "status"
                    ]
                    == "done"
                )
            finally:
                worker.close()

        coordinator_log = project.audit_directory(outer_id, coordinator.delegation_id)
        for call in calls:
            grandchild_log = (
                coordinator_log
                / "logs"
                / "delegate"
                / call["arguments"]["delegation_id"]
            )
            assert (grandchild_log / "events.jsonl").is_file()
        assert stop.stop(coordinator.run_id).get("decision") != "block"
        assert stop.stop(outer_id).get("decision") != "block"
