"""Exercises a required parallel child failure while its sibling is active."""

import pytest
from parallel_delegation.mcp_endpoint import DelegationMcpEndpoint
from parallel_delegation.parallel_child_starter import ParallelChildStarter
from parallel_delegation.project_fixture import DelegationProjectFixture
from parallel_delegation.run_audit import DelegationRunAudit

"""
solid-name: TestParallelExhaustedChild
solid-category: unit-test
solid-spec: [SPEC-081]
solid-description: Verifies that required child failure remains pending until the surviving sibling settles.
"""


@pytest.mark.usefixtures("isolated_delegation_home")
class TestParallelExhaustedChild:
    def test_reports_exhaustion_without_releasing_outside_work(self, workflow_harness):
        project = DelegationProjectFixture(
            workflow_harness.root, "subagent", parallel_group=True, engine_step=True
        )
        project.prepared["units"] = project.units[:2]
        parent = DelegationMcpEndpoint(project.root, "parent")
        prepared = workflow_harness.script.preparation(parent)
        parent_id = prepared["run_id"]
        ready = workflow_harness.dispatch.submit(parent, prepared, project)
        rejected, survivor = ready["delegations"]
        (child,) = ParallelChildStarter().start(project, [survivor])
        reason = "Native worker launch failed"
        for outstanding in (2, 2, 1):
            waiting = parent.call(
                "flow_next",
                {
                    "run_id": parent_id,
                    "delegation_failures": [
                        {
                            "delegation_id": rejected["arguments"]["delegation_id"],
                            "reason": reason,
                        }
                    ],
                },
            )
            workflow_harness.waiting.check(waiting, outstanding)
            offers = waiting.get("delegations", [])
            if offers:
                (rejected,) = offers

        child.finish(workflow_harness.script)
        failed = parent.next(parent_id)
        audit = DelegationRunAudit(project, parent_id, workflow_harness.read_events)

        assert failed["status"] == "failed"
        assert reason in failed["error"]
        assert not failed.get("steps")
        assert {"prepare_command", "prepare_summary"}.isdisjoint(
            event.get("step_id") for event in audit.parent_events()
        )
