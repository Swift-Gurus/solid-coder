"""Verifies acceptance of a committed workflow child after the backend response is lost."""

from time import time

import pytest
from harness.delegation.delegation_database import DelegationDatabase
from harness.delegation.session.session_lease_store import SessionLeaseStore
from parallel_delegation.detached_session_setup import detached_session
from parallel_delegation.linked_process_environment import isolated_linked_processes

__all__ = ["detached_session"]

"""
solid-name: TestDetachedSessionReceipt
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies acceptance of a committed workflow child after the backend response is lost.
"""


@pytest.mark.usefixtures(isolated_linked_processes.__name__)
class TestDetachedSessionReceipt:
    def test_committed_child_is_accepted_when_backend_loses_final_response(
        self, detached_session
    ):
        parent, _ = detached_session.case.execution.admit()
        token = next(iter(detached_session.progress.wait_for_started(2)))
        detached_session.workers.lose_receipt(token)

        detached_session.workers.release(token)
        detached_session.progress.wait_for_finished(token)
        detached_session.progress.wait_for_started(3)
        detached_session.case.parent.call("flow_next", {"run_id": parent})

        accepted = [
            event
            for event in detached_session.case.events.read(
                detached_session.case.locations.parent_dir(parent) / "events.jsonl"
            )
            if event["event"] == "delegation_accepted"
            and event["delegation_id"] == token
        ]
        assert len(accepted) == 1
        leases = SessionLeaseStore(DelegationDatabase(), time, 10)
        assert leases.latest(detached_session.case.root, token).delivery == 1
