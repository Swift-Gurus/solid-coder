"""Exercises a held parent advance through the public workflow MCP endpoint."""

from queue import Empty

import pytest
from parallel_delegation.detached_session_setup import detached_session
from parallel_delegation.linked_process_environment import isolated_linked_processes

__all__ = ["detached_session"]

"""
solid-name: TestParallelCompletionWait
solid-category: unit-test
solid-spec: [SPEC-081]
solid-description: Verifies a held parent submission lets the same MCP connection serve other requests while session workers settle.
"""


@pytest.mark.usefixtures(isolated_linked_processes.__name__)
@pytest.mark.parametrize("detached_session", [{"parallel_group": True}], indirect=True)
class TestParallelCompletionWait:
    def test_parent_submission_remains_pending_until_all_detached_workers_settle(
        self, detached_session
    ):
        case = detached_session.case
        started = case.parent.call(
            "flow_start", {"flow": "acceptance-review-parent", "isolated": True}
        )
        owner = started["run_id"]
        with case.parent.connect() as connection:
            connection.send_tool(
                1,
                "flow_next",
                {"run_id": owner, "outputs": {"prepare-1": case.project.prepared}},
            )
            first = detached_session.progress.wait_for_started(2)
            released = min(first)
            detached_session.workers.release(released)
            all_workers = detached_session.progress.wait_for_started(3)
            connection.send(2, "tools/list", {})

            assert connection.receive(2)["result"]["tools"]
            with pytest.raises(Empty):
                connection.receive(1, timeout=0.15)

            detached_session.workers.finish()
            result = connection.receive_tool(1)

        assert len(all_workers - first) == 1
        assert [step["step_id"] for step in result["steps"]] == ["prepare_summary"]
