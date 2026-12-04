"""Verifies separate native grandchildren can run while both detached workflow owners wait."""

import sys
from pathlib import Path

import pytest
from parallel_delegation.detached_session_setup import detached_session
from parallel_delegation.linked_process_environment import isolated_linked_processes

_REPOSITORY = Path(__file__).resolve().parents[4]
sys.path.insert(
    0, str(_REPOSITORY / "testSupport" / "integration-tests" / "hooks" / "stop")
)
from stop_process_client import StopProcessClient

"""
solid-name: TestDetachedNativeGrandchildren
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies separate native grandchildren can run while both detached workflow owners wait.
"""


@pytest.mark.usefixtures(isolated_linked_processes.__name__)
class TestDetachedNativeGrandchildren:
    @pytest.mark.parametrize(
        detached_session.__name__,
        [{"limit": 2, "nested": True, "native_inner": True}],
        indirect=True,
    )
    def test_configured_session_presents_concurrent_grandchild_offers_and_keeps_both_owners(
        self, detached_session
    ):
        parent = detached_session.case.execution.start_outer()
        launched = detached_session.progress.wait_for_started(3)
        admitted = next(
            event
            for event in detached_session.case.events.read(
                detached_session.case.locations.parent_dir(parent) / "events.jsonl"
            )
            if event["event"] == "delegation_admitted"
        )
        coordinator = admitted["delegation_id"]
        ready = detached_session.case.parent.call("flow_next", {"run_id": parent})
        independent = ready["steps"][0]
        waiting = detached_session.case.parent.call(
            "flow_next",
            {
                "run_id": parent,
                "outputs": {independent["instance_id"]: {"heading": "Outer"}},
            },
        )
        stop = StopProcessClient(detached_session.case.project.root, _REPOSITORY)

        assert len(launched - {coordinator}) == 2
        assert independent["step_id"] == "outer_summary"
        assert waiting["status"] == "waiting"
        assert stop.stop(parent).get("decision") == "block"
        assert stop.stop(admitted["child_run_id"]).get("decision") == "block"
        detached_session.workers.finish()
        detached_session.progress.wait_for_finished(coordinator)
        finished = detached_session.case.parent.call("flow_next", {"run_id": parent})
        assert [step["step_id"] for step in finished["steps"]] == ["finalize"]
