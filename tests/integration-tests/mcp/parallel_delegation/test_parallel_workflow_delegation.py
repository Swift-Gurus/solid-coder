"""Exercises SPEC-080 through registered MCP tools and persisted runs."""

import pytest
from parallel_delegation.project_fixture import DelegationProjectFixture

"""
solid-name: TestParallelWorkflowDelegation
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies the typed and ordered inline results from an accepted review workflow.
"""


@pytest.mark.usefixtures("isolated_delegation_home")
class TestParallelWorkflowDelegation:
    def test_inline_control_publishes_ordered_typed_envelopes(self, workflow_harness):
        project = DelegationProjectFixture(workflow_harness.root / "inline", None)
        results = workflow_harness.inline.collect(project)
        assert [entry["item"] for entry in results] == project.units
        assert len({entry["instance_id"] for entry in results}) == len(project.units)
        assert [entry["outputs"] for entry in results] == [
            {"finding": f"{unit['symbol']} finding", "accepted": True}
            for unit in project.units
        ]
