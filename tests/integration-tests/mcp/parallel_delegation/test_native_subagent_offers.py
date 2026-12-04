"""Exercises native subagent capability and offer fencing through production MCP."""

import pytest
from parallel_delegation.linked_delegation_case_factory import (
    LinkedDelegationCaseFactory,
)
from parallel_delegation.linked_flow_process import LinkedFlowProcess
from parallel_delegation.linked_process_environment import isolated_linked_processes

"""
solid-name: TestNativeSubagentOffers
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies reuse of a native offer and slot release when the assigned worker completes.
"""


@pytest.mark.usefixtures(isolated_linked_processes.__name__)
class TestNativeSubagentOffers:
    def test_capacity_one_reoffers_same_token_and_releases_slot_after_completion(
        self, tmp_path
    ):
        case = LinkedDelegationCaseFactory().make(
            tmp_path / "project",
            isolated=True,
            host={"native_subagents": True, "max_subagents": 1},
        )
        parent, first = case.execution.admit()
        ack = case.execution.acknowledge(parent)
        worker = LinkedFlowProcess(case.project.root, "native-child")
        worker.call("flow_start", first[0])

        held = case.parent.call("flow_next", {"run_id": parent})
        case.children.complete_child(first[0])
        released = case.parent.call("flow_next", {"run_id": parent})

        assert len(first) == 1
        assert [entry["arguments"] for entry in ack["delegations"]] == first
        assert held.get("delegations", []) == []
        assert len(released["delegations"]) == 1
        assert released["delegations"][0]["arguments"] != first[0]
