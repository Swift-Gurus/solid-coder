"""Exercises SPEC-080 through registered MCP tools and persisted runs."""

import sys
from pathlib import Path

import pytest
from parallel_delegation.child_workflow import DelegationChildWorkflow
from parallel_delegation.mcp_endpoint import DelegationMcpEndpoint
from parallel_delegation.project_fixture import DelegationProjectFixture

_REPOSITORY = Path(__file__).resolve().parents[4]
sys.path.insert(
    0, str(_REPOSITORY / "testSupport" / "integration-tests" / "hooks" / "stop")
)
from stop_process_client import StopProcessClient

"""
solid-name: TestParallelTerminalBlock
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies delegated work prevents the owner from going terminal before it is consumed.
"""


@pytest.mark.usefixtures("isolated_delegation_home")
class TestParallelTerminalBlock:
    @pytest.mark.parametrize("batch", [False, True], ids=["short", "batch"])
    def test_parallel_group_blocks_terminal_transition_without_a_consumer(
        self, workflow_harness, batch
    ):
        project = DelegationProjectFixture(
            workflow_harness.root / "group",
            "subagent",
            parallel_group=True,
            batch=batch,
        )
        parent = DelegationMcpEndpoint(project.root, "parent")
        prepared = workflow_harness.script.preparation(parent)
        parent_id = prepared["run_id"]
        ready = workflow_harness.dispatch.submit(parent, prepared, project)
        calls = workflow_harness.frontier.subagent_calls(ready, len(project.units))
        workflow_harness.waiting.check(ready, len(calls))
        stop = StopProcessClient(project.root, _REPOSITORY)
        assert stop.stop(parent_id).get("decision") == "block"
        for call in calls:
            endpoint = DelegationMcpEndpoint(
                project.root, call["arguments"]["delegation_id"]
            )
            started = endpoint.call(call["tool"], call["arguments"])
            DelegationChildWorkflow(endpoint, call, started).finish(
                workflow_harness.script
            )
        released = parent.next(parent_id)
        workflow_harness.frontier.assert_independent_step(released)
        assert (
            workflow_harness.driver.submit(parent, parent_id, released)["status"]
            == "done"
        )
        assert stop.stop(parent_id).get("decision") != "block"
