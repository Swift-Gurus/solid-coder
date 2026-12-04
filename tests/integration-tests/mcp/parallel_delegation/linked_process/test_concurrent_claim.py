"""Verifies the durable linked-child protocol across production MCP processes."""

import json
from concurrent.futures import ThreadPoolExecutor

import pytest
from parallel_delegation.linked_delegation_case_factory import (
    LinkedDelegationCaseFactory,
)
from parallel_delegation.linked_flow_process import LinkedFlowProcess
from parallel_delegation.linked_process_environment import isolated_linked_processes

"""
solid-name: TestConcurrentLinkedClaim
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies that concurrent claims reopen the same assigned child.
"""


@pytest.mark.usefixtures(isolated_linked_processes.__name__)
class TestConcurrentLinkedClaim:
    @pytest.mark.parametrize("isolated", [False, True], ids=["main", "isolated"])
    def test_concurrent_redelivery_after_admission_reopens_one_child(
        self, tmp_path, isolated
    ):
        case = LinkedDelegationCaseFactory().make(
            tmp_path / "project", isolated=isolated
        )
        parent_id, offers = case.execution.admit()
        first = LinkedFlowProcess(case.project.root, "worker-one")
        duplicate = LinkedFlowProcess(case.project.root, "worker-two")

        with ThreadPoolExecutor(max_workers=2) as workers:
            start = workers.submit(first.call, "flow_start", offers[0])
            replay = workers.submit(duplicate.call, "flow_start", offers[0])
            child = start.result()
            duplicate_child = replay.result()
        next_step = first.call(
            "flow_next",
            {
                "run_id": child["run_id"],
                "outputs": {child["steps"][0]["instance_id"]: {"finding": "observed"}},
            },
        )

        assert child["run_id"] == duplicate_child["run_id"]
        assert [step["step_id"] for step in next_step["steps"]] == ["publish"]
        assert (
            case.project.prepared["review_file"]["content"]
            in child["steps"][0]["prompt"]
        )
        directory = (
            case.locations.parent_dir(parent_id)
            / "logs/delegate"
            / offers[0]["delegation_id"]
        )
        metadata = json.loads((directory / "run-metadata.json").read_text())
        assert metadata["params"]["review_file"] == case.project.prepared["review_file"]
        assert [
            event["run_id"]
            for event in case.events.read(directory / "events.jsonl")
            if event["event"] == "run_started"
        ] == [child["run_id"]]
        assert [
            event["step_id"]
            for event in case.events.read(
                case.locations.parent_dir(parent_id) / "events.jsonl"
            )
            if event["event"] == "step_completed"
        ] == ["prepare"]
        assert {
            path.name
            for path in (
                case.locations.parent_dir(parent_id) / "logs/delegate"
            ).iterdir()
        } == {offer["delegation_id"] for offer in offers}
