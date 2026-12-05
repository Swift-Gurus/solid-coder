"""Exercises parallel expansions that do not create workers."""

import pytest
from parallel_delegation.mcp_endpoint import DelegationMcpEndpoint
from parallel_delegation.project_fixture import DelegationProjectFixture

"""
solid-name: TestParallelEmptyGroup
solid-category: unit-test
solid-spec: [SPEC-081]
solid-description: Verifies that empty and wholly skipped parallel groups release the next parent step.
"""


@pytest.mark.usefixtures("isolated_delegation_home")
class TestParallelEmptyGroup:
    @pytest.mark.parametrize("skip_items", [False, True], ids=["empty", "skipped"])
    @pytest.mark.parametrize("parallel_group", [True, False], ids=["group", "include"])
    def test_zero_eligible_workers_release_the_parent(
        self, workflow_harness, parallel_group, skip_items
    ):
        project = DelegationProjectFixture(
            workflow_harness.root,
            "subagent",
            parallel_group=parallel_group,
            parallel_include=not parallel_group,
        )
        project.prepared["units"] = [
            {**unit, "enabled": False} for unit in project.units if skip_items
        ]
        parent = DelegationMcpEndpoint(project.root, "parent")
        prepared = workflow_harness.script.preparation(parent)
        released = workflow_harness.dispatch.submit(parent, prepared, project)

        assert released["status"] == "ready"
        assert not released.get("delegations")
        assert [step["step_id"] for step in released["steps"]] == ["prepare_summary"]
