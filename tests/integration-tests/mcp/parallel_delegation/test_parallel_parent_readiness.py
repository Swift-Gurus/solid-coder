"""Exercises the parallel boundary through registered MCP tools."""

import pytest
from parallel_delegation.mcp_endpoint import DelegationMcpEndpoint
from parallel_delegation.parallel_child_starter import ParallelChildStarter
from parallel_delegation.project_fixture import DelegationProjectFixture
from parallel_delegation.run_audit import DelegationRunAudit

"""
solid-name: TestParallelParentReadiness
solid-category: unit-test
solid-spec: [SPEC-081]
solid-description: Verifies that a parallel boundary withholds independent model and engine work until both children settle.
"""


@pytest.mark.usefixtures("isolated_delegation_home")
class TestParallelParentReadiness:
    @pytest.mark.parametrize("parallel_group", [True, False], ids=["group", "include"])
    def test_holds_ready_parent_work_until_both_children_settle(
        self, workflow_harness, parallel_group
    ):
        project = DelegationProjectFixture(
            workflow_harness.root,
            "subagent",
            parallel_group=parallel_group,
            parallel_include=not parallel_group,
            engine_step=True,
        )
        project.prepared["units"] = project.units[:2]
        parent = DelegationMcpEndpoint(project.root, "parent")
        prepared = workflow_harness.script.preparation(parent)
        parent_id = prepared["run_id"]
        ready = workflow_harness.dispatch.submit(parent, prepared, project)
        calls = ready["delegations"]
        assert len(calls) == 2
        audit = DelegationRunAudit(project, parent_id, workflow_harness.read_events)

        assert {"prepare_command", "prepare_summary"}.isdisjoint(
            event.get("step_id") for event in audit.parent_events()
        )
        assert not ready.get("steps")

        first, second = ParallelChildStarter().start(project, calls)
        second.finish(workflow_harness.script)
        parent = DelegationMcpEndpoint(project.root, "parent")
        workflow_harness.waiting.check(parent.next(parent_id), 1)
        assert {"prepare_command", "prepare_summary"}.isdisjoint(
            event.get("step_id") for event in audit.parent_events()
        )

        first.finish(workflow_harness.script)
        released = parent.next(parent_id)

        assert [step["step_id"] for step in released["steps"]] == ["prepare_summary"]
        assert [
            event["step_id"]
            for event in audit.parent_events()
            if event["event"] == "step_completed"
            and event["step_id"] == "prepare_command"
        ] == ["prepare_command"]
