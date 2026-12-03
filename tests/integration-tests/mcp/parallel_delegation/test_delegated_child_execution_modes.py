"""Compares delegated child execution modes through a native MCP handoff."""

import pytest
from parallel_delegation.child_execution_mode_fixture import child_execution_mode_case
from parallel_delegation.delegated_child_submissions import DelegatedChildSubmissions
from parallel_delegation.linked_flow_process import LinkedFlowProcess
from parallel_delegation.linked_process_environment import isolated_linked_processes

"""
solid-name: TestDelegatedChildExecutionModes
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies native delegation preserves child results across batched and sequential execution.
"""


@pytest.mark.usefixtures(
    isolated_linked_processes.__name__, child_execution_mode_case.__name__
)
class TestDelegatedChildExecutionModes:
    @pytest.mark.parametrize(
        ("mode", "include_mode", "selector", "nested_mode", "expected_submissions"),
        [
            ("aggregate", None, "subagent", None, 1),
            ("granular", None, "subagent", None, 2),
            ("aggregate", "granular", "subagent", None, 2),
            ("granular", "aggregate", "subagent", None, 1),
            ("granular", "aggregate", None, None, 1),
            ("granular", "aggregate", "subagent", "inherited", 1),
            ("granular", "aggregate", "subagent", "granular", 2),
        ],
    )
    def test_child_mode_changes_submission_count_and_preserves_ordered_outputs(
        self, child_execution_mode_case, expected_submissions
    ):
        case, expected, expected_join = child_execution_mode_case
        parent_id, (offer,) = case.execution.admit()
        worker = LinkedFlowProcess(case.project.root, "worker")
        driver = DelegatedChildSubmissions(worker.call, expected)

        finished, submissions = driver.submit(offer)
        joined = case.execution.acknowledge(parent_id)

        assert finished["status"] == joined["status"] == "done"
        child_log = case.project.audit_directory(parent_id, offer["delegation_id"])
        assert [
            (event["step_id"].rsplit(".", 1)[-1], event["outputs"])
            for event in case.events.read(child_log / "events.jsonl")
            if event["event"] == "step_completed"
        ] == list(expected.items())
        parent_log = case.locations.parent_dir(parent_id) / "events.jsonl"
        assert [
            event["result"]["outputs"]
            for event in case.events.read(parent_log)
            if event["event"] == "delegation_accepted"
        ] == [expected_join]
        assert submissions == expected_submissions
