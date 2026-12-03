"""Exercises native subagent capability and offer fencing through production MCP."""

import pytest
from parallel_delegation.linked_delegation_case_factory import (
    LinkedDelegationCaseFactory,
)
from parallel_delegation.linked_process_environment import isolated_linked_processes

"""
solid-name: TestUnavailableNativeSubagentHost
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies rejection of native offers for an unavailable host before a claim.
"""


@pytest.mark.usefixtures(isolated_linked_processes.__name__)
class TestUnavailableNativeSubagentHost:
    def test_explicitly_unavailable_host_records_launch_failure_before_claim(
        self, tmp_path
    ):
        case = LinkedDelegationCaseFactory().make(
            tmp_path / "project", isolated=True, host={"native_subagents": False}
        )

        parent, offers = case.execution.admit()

        assert offers == []
        failures = [
            event
            for event in case.events.read(
                case.locations.parent_dir(parent) / "events.jsonl"
            )
            if event["event"] == "delegation_failed"
        ]
        assert len(failures) == 3
        assert all("native subagent" in event["reason"] for event in failures)
