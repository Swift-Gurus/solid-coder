"""Exercises a native completion collect on the same MCP connection as its children."""

from queue import Empty

import pytest
from parallel_delegation.linked_child_execution import LinkedChildExecution
from parallel_delegation.linked_delegation_case_factory import (
    LinkedDelegationCaseFactory,
)
from parallel_delegation.linked_flow_tool_calls import LinkedFlowToolCalls
from parallel_delegation.linked_process_environment import isolated_linked_processes

"""
solid-name: TestNativeCompletionTransport
solid-category: unit-test
solid-spec: [SPEC-081]
solid-description: Verifies a pending native collect allows child submissions on its connection and surfaces a released slot once.
"""


@pytest.mark.usefixtures(isolated_linked_processes.__name__)
class TestNativeCompletionTransport:
    def test_child_completion_releases_one_queued_offer_and_preserves_the_barrier(
        self, tmp_path
    ):
        case = LinkedDelegationCaseFactory().make(
            tmp_path / "project",
            isolated=True,
            parallel_group=True,
            worker_setting="subagent",
            host={"native_subagents": True, "max_subagents": 2},
        )
        owner, (first_offer, second_offer) = case.execution.admit()
        with case.parent.connect() as connection:
            calls = LinkedFlowToolCalls(connection)
            workers = LinkedChildExecution(calls.call)
            first = calls.call("flow_start", first_offer)
            second = calls.call("flow_start", second_offer)
            connection.send_tool(1, "flow_next", {"run_id": owner})
            with pytest.raises(Empty):
                connection.receive(1, timeout=0.15)

            workers.complete_started(first)
            (queued_offer,) = connection.receive_tool(1)["delegations"]
            queued = calls.call("flow_start", queued_offer["arguments"])
            connection.send_tool(2, "flow_next", {"run_id": owner})
            workers.complete_started(second)
            with pytest.raises(Empty):
                connection.receive(2, timeout=0.15)

            workers.complete_started(queued)
            released = connection.receive_tool(2)

        assert queued_offer["arguments"]["delegation_id"] not in {
            first_offer["delegation_id"],
            second_offer["delegation_id"],
        }
        assert [step["step_id"] for step in released["steps"]] == ["prepare_summary"]
