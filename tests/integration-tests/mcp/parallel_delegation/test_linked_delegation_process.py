"""Verifies the durable linked-child protocol across production MCP processes."""

import pytest
from parallel_delegation.linked_delegation_case_factory import (
    LinkedDelegationCaseFactory,
)
from parallel_delegation.linked_flow_tool_calls import LinkedFlowToolCalls
from parallel_delegation.linked_parent_execution import LinkedParentExecution
from parallel_delegation.linked_process_environment import isolated_linked_processes

"""
solid-name: TestLinkedDelegationProcess
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies worker-mode admission through the configured project backend.
"""


@pytest.mark.usefixtures(isolated_linked_processes.__name__)
class TestLinkedDelegationProcess:
    @pytest.mark.parametrize(
        ("worker_setting", "expected_mode", "offer_count"),
        [(None, "session", 0), ("session", "session", 0), ("subagent", "subagent", 3)],
    )
    def test_parallel_group_admits_the_configured_project_worker_mode(
        self, tmp_path, worker_setting, expected_mode, offer_count
    ):
        case = LinkedDelegationCaseFactory().make(
            tmp_path / "project",
            isolated=True,
            selector=None,
            parallel_group=True,
            worker_setting=worker_setting,
        )

        with case.parent.connect() as connection:
            calls = LinkedFlowToolCalls(connection)
            parent_id, offers = LinkedParentExecution(
                calls.call, case.project.prepared, True, parallel_group=True
            ).admit()

        assert len(offers) == offer_count
        assert [
            event["worker_mode"]
            for event in case.events.read(
                case.locations.parent_dir(parent_id) / "events.jsonl"
            )
            if event["event"] == "delegation_admitted" and event["attempt"] == 1
        ] == [expected_mode] * 3
