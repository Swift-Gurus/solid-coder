"""Exercises parallel-group entry and completion through registered MCP tools."""

import pytest
from parallel_delegation.mcp_endpoint import DelegationMcpEndpoint
from parallel_delegation.parallel_child_starter import ParallelChildStarter
from parallel_delegation.parallel_readiness_workflow import ParallelReadinessWorkflow
from parallel_delegation.project_fixture import DelegationProjectFixture
from parallel_delegation.run_audit import DelegationRunAudit

"""
solid-name: TestParallelGroupPrerequisites
solid-category: unit-test
solid-spec: [SPEC-081]
solid-description: Verifies outside prerequisites and group-local automatic work ordering.
"""


@pytest.mark.usefixtures("isolated_delegation_home")
class TestParallelGroupPrerequisites:
    def test_waits_for_every_outside_prerequisite_then_drains_group_work(
        self, workflow_harness
    ):
        project = DelegationProjectFixture(
            workflow_harness.root, "subagent", parallel_group=True
        )
        ParallelReadinessWorkflow().stage(project.root)
        project.prepared["units"] = project.units[:1]
        parent = DelegationMcpEndpoint(project.root, "parent")
        prepared = workflow_harness.script.preparation(parent)
        parent_id = prepared["run_id"]
        prerequisite = workflow_harness.dispatch.submit(parent, prepared, project)

        assert not prerequisite.get("delegations")
        assert [step["step_id"] for step in prerequisite["steps"]] == [
            "prepare_summary"
        ]

        ready = workflow_harness.driver.submit(parent, parent_id, prerequisite)
        assert len(ready["delegations"]) == 2
        audit = DelegationRunAudit(project, parent_id, workflow_harness.read_events)
        first, second = ParallelChildStarter().start(project, ready["delegations"])
        second.finish(workflow_harness.script)
        workflow_harness.waiting.check(parent.next(parent_id), 1)
        assert all(
            not event.get("step_id", "").endswith(".group_command")
            for event in audit.parent_events()
        )

        first.finish(workflow_harness.script)
        assert parent.next(parent_id)["status"] == "done"
        assert [
            event["outputs"]
            for event in audit.parent_events()
            if event["event"] == "step_completed"
            and event["step_id"].endswith(".group_command")
        ] == [{"checked": True}]
