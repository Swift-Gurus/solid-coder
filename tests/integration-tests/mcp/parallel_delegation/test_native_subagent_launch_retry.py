"""Exercises native subagent capability and offer fencing through production MCP."""

import pytest
from parallel_delegation.linked_delegation_case_factory import (
    LinkedDelegationCaseFactory,
)
from parallel_delegation.linked_process_environment import isolated_linked_processes

"""
solid-name: TestNativeSubagentLaunchRetry
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies native launch failure retries only its reported assignment.
"""


@pytest.mark.usefixtures(isolated_linked_processes.__name__)
class TestNativeSubagentLaunchRetry:
    def test_driver_launch_failure_retries_only_the_reported_offer(self, tmp_path):
        case = LinkedDelegationCaseFactory().make(tmp_path / "project", isolated=True)
        parent, offered = case.execution.admit()
        reason = "Native launch refused the assigned subagent"

        response = case.parent.call(
            "flow_next",
            {
                "run_id": parent,
                "delegation_failures": [
                    {"delegation_id": offered[0]["delegation_id"], "reason": reason}
                ],
            },
        )

        assert [step["step_id"] for step in response["steps"]] == ["prepare_summary"]
        events = case.events.read(case.locations.parent_dir(parent) / "events.jsonl")
        assert [
            event["reason"] for event in events if event["event"] == "delegation_failed"
        ] == [reason]
        assert [
            event["assignment_id"]
            for event in events
            if event["event"] == "delegation_admitted" and event["attempt"] == 2
        ] == [offered[0]["delegation_id"]]
