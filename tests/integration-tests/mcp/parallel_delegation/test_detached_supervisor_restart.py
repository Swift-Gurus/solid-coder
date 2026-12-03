"""Verifies supervisor replacement preserves active leases and replenishes worker capacity."""

from time import time

import pytest
from harness.delegation.delegation_database import DelegationDatabase
from harness.delegation.session.session_lease_store import SessionLeaseStore
from parallel_delegation.detached_session_setup import detached_session
from parallel_delegation.linked_process_environment import isolated_linked_processes

__all__ = ["detached_session"]

"""
solid-name: TestDetachedSupervisorRestart
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies supervisor replacement preserves active leases and replenishes worker capacity.
"""


@pytest.mark.usefixtures(isolated_linked_processes.__name__)
class TestDetachedSupervisorRestart:
    def test_supervisor_restart_preserves_running_leases_and_replenishes_a_slot(
        self, detached_session
    ):
        parent, _ = detached_session.case.execution.admit()
        first = detached_session.progress.wait_for_started(2)

        original = detached_session.supervisor.stop()
        detached_session.case.parent.call("flow_next", {"run_id": parent})
        detached_session.supervisor.wait_for_replacement(original)
        detached_session.workers.release(next(iter(first)))
        restarted = detached_session.progress.wait_for_started(3)

        assert first < restarted
        leases = SessionLeaseStore(DelegationDatabase(), time, 10)
        assert all(
            leases.latest(detached_session.case.root, token).delivery == 1
            for token in restarted
        )
