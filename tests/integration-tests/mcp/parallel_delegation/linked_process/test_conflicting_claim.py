"""Verifies the durable linked-child protocol across production MCP processes."""

import pytest
from parallel_delegation.linked_delegation_case_factory import (
    LinkedDelegationCaseFactory,
)
from parallel_delegation.linked_flow_process import LinkedFlowProcess
from parallel_delegation.linked_process_environment import isolated_linked_processes
from parallel_delegation.linked_project_configuration import LinkedProjectConfiguration

"""
solid-name: TestConflictingLinkedClaim
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies that conflicting claims leave the assigned child available.
"""


@pytest.mark.usefixtures(isolated_linked_processes.__name__)
class TestConflictingLinkedClaim:
    def test_conflicting_claims_leave_the_issued_assignment_available(self, tmp_path):
        case = LinkedDelegationCaseFactory().make(tmp_path / "project", isolated=True)
        wrong_project = tmp_path / "other"
        LinkedProjectConfiguration().configure(wrong_project)
        _, offers = case.execution.admit()
        offer = offers[0]
        worker = LinkedFlowProcess(case.project.root, "worker")
        outsider = LinkedFlowProcess(wrong_project, "wrong-project")

        bad_workflow = worker.exchange("flow_start", {**offer, "flow": "another"})
        bad_parent = worker.exchange(
            "flow_start", {**offer, "parent_run_id": "another"}
        )
        bad_project = outsider.exchange("flow_start", offer)
        child = worker.call("flow_start", offer)

        assert bad_workflow["result"]["isError"]
        assert bad_parent["result"]["isError"]
        assert bad_project["result"]["isError"]
        assert [step["step_id"] for step in child["steps"]] == ["inspect"]
