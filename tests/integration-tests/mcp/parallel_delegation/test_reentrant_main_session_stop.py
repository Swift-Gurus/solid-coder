"""Exercises SPEC-080 through registered MCP tools and persisted runs."""

import sys
from pathlib import Path

import pytest
from parallel_delegation.mcp_endpoint import DelegationMcpEndpoint
from parallel_delegation.project_fixture import DelegationProjectFixture

_REPOSITORY = Path(__file__).resolve().parents[4]
sys.path.insert(
    0, str(_REPOSITORY / "testSupport" / "integration-tests" / "hooks" / "stop")
)
from stop_process_client import StopProcessClient

"""
solid-name: TestReentrantMainSessionStop
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies a reentrant main-session Stop preserves outstanding child work.
"""


@pytest.mark.usefixtures("isolated_delegation_home")
class TestReentrantMainSessionStop:
    def test_reentrant_main_session_stop_keeps_outstanding_children(
        self, workflow_harness
    ):
        project = DelegationProjectFixture(
            workflow_harness.root / "main-stop", "subagent"
        )
        parent = DelegationMcpEndpoint(project.root, "parent-stop")
        prepared = parent.call("flow_start", {"flow": "acceptance-review-parent"})
        ready = parent.next(
            None, {prepared["steps"][0]["instance_id"]: project.prepared}
        )
        parent.next(
            None,
            {
                ready["steps"][0]["instance_id"]: workflow_harness.script.submission(
                    ready["steps"][0]
                )
            },
        )

        stop = StopProcessClient(project.root, _REPOSITORY, "parent-stop")
        result = stop.stop(None, repeated=True)

        assert result.get("decision") == "block"
