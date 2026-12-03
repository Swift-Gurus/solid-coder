"""Checks recovery after cancelling the driver's held workflow MCP request."""

from queue import Empty

import pytest
from parallel_delegation.detached_session_setup import detached_session
from parallel_delegation.linked_process_environment import isolated_linked_processes

__all__ = ["detached_session"]

"""
solid-name: TestCancelledParallelWait
solid-category: unit-test
solid-spec: [SPEC-081]
solid-description: Verifies cancelling a held request detaches the driver and leaves child outcomes available after reconnect.
"""


@pytest.mark.usefixtures(isolated_linked_processes.__name__)
@pytest.mark.parametrize("detached_session", [{"parallel_group": True}], indirect=True)
class TestCancelledParallelWait:
    def test_cancelled_request_detaches_without_losing_the_group(
        self, detached_session
    ):
        case = detached_session.case
        with case.parent.connect() as connection:
            owner = detached_session.submit_preparation(connection, 1)
            detached_session.progress.wait_for_started(2)
            connection.send(None, "notifications/cancelled", {"requestId": 1})
            connection.send(2, "tools/list", {})
            connection.receive(2)

            with case.parent.connect() as reopened:
                reopened.send_tool(1, "flow_next", {"run_id": owner})
                detached_session.workers.finish()
                result = reopened.receive_tool(1)

            with pytest.raises(Empty):
                connection.receive(1, timeout=0.15)

        events = case.events.read(case.locations.parent_dir(owner) / "events.jsonl")
        assert [step["step_id"] for step in result["steps"]] == ["prepare_summary"]
        assert (
            sum(
                event["event"] == "step_completed" and event.get("step_id") == "prepare"
                for event in events
            )
            == 1
        )
        assert sum(event["event"] == "delegation_accepted" for event in events) == 3
