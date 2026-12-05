"""Exercises SPEC-080 through registered MCP tools and persisted runs."""

import json
import sys
from pathlib import Path

import pytest
from parallel_delegation.child_workflow import DelegationChildWorkflow
from parallel_delegation.mcp_endpoint import DelegationMcpEndpoint
from parallel_delegation.project_fixture import DelegationProjectFixture
from parallel_delegation.run_audit import DelegationRunAudit

_REPOSITORY = Path(__file__).resolve().parents[4]
sys.path.insert(
    0, str(_REPOSITORY / "testSupport" / "integration-tests" / "hooks" / "stop")
)
from stop_process_client import StopProcessClient

"""
solid-name: TestReviewSubagentJoin
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies native children receive typed work and join in serial result order.
"""


@pytest.mark.usefixtures("isolated_delegation_home")
class TestReviewSubagentJoin:
    def test_subagents_claim_typed_work_and_join_results_in_inline_order(
        self, workflow_harness
    ):
        project = DelegationProjectFixture(
            workflow_harness.root / "subagent", "subagent"
        )
        parent = DelegationMcpEndpoint(project.root, "parent")
        prepared = workflow_harness.script.preparation(parent)
        parent_id = prepared["run_id"]
        ready = workflow_harness.dispatch.submit(parent, prepared, project)
        workflow_harness.frontier.assert_independent_step(ready)
        calls = workflow_harness.frontier.subagent_calls(ready, len(project.units))

        audit = DelegationRunAudit(project, parent_id, workflow_harness.read_events)
        parent_events = json.dumps(audit.parent_events())
        children = []
        for index, call in enumerate(calls):
            delegation_id = call["arguments"]["delegation_id"]
            assert delegation_id in parent_events
            endpoint = DelegationMcpEndpoint(project.root, f"subagent-{index}")
            started = endpoint.call(call["tool"], call["arguments"])
            children.append(DelegationChildWorkflow(endpoint, call, started))
        audit.assert_bound_work(children)

        replayed = DelegationMcpEndpoint(project.root, "subagent-0")
        assert (
            replayed.call(calls[0]["tool"], calls[0]["arguments"])["run_id"]
            == children[0].run_id
        )
        waiting = workflow_harness.driver.submit(parent, parent_id, ready)
        workflow_harness.waiting.check(waiting, len(children))
        workflow_harness.polling.assert_poll_preserves_turn(
            parent, parent_id, len(children), audit
        )
        stop = StopProcessClient(project.root, _REPOSITORY)
        assert stop.stop(parent_id).get("decision") == "block"
        assert stop.stop(children[0].run_id).get("decision") == "block"

        by_symbol = {
            workflow_harness.script.submission(child.started["steps"][0])[
                "finding"
            ]: child
            for child in children
        }
        source_order = [
            by_symbol[f"{unit['symbol']} finding"] for unit in project.units
        ]
        for outstanding, child in enumerate(source_order[:0:-1], start=1):
            child.finish(workflow_harness.script)
            workflow_harness.waiting.check(
                parent.next(parent_id), len(children) - outstanding
            )
        source_order[0].finish(workflow_harness.script)

        recovered = DelegationMcpEndpoint(project.root, "parent")
        joined = recovered.next(parent_id)
        expected = workflow_harness.inline.collect(
            DelegationProjectFixture(workflow_harness.root / "inline-parity", None)
        )
        workflow_harness.outcome.assert_parity(joined, expected)
        workflow_harness.outcome.assert_parity(recovered.next(parent_id), expected)
        finished = workflow_harness.driver.submit(recovered, parent_id, joined)
        assert finished["status"] == "done", finished
        assert stop.stop(parent_id).get("decision") != "block"
        audit.assert_completion(children)
