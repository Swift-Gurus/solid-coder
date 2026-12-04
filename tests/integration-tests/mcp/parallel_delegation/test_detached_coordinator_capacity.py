"""Verifies coordinator capacity is returned while children run and reacquired for finalization."""

from time import time

import pytest
from harness.delegation.delegation_database import DelegationDatabase
from harness.delegation.session.session_lease_store import SessionLeaseStore
from parallel_delegation.detached_session_setup import detached_session
from parallel_delegation.linked_process_environment import isolated_linked_processes

"""
solid-name: TestDetachedCoordinatorCapacity
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies coordinator capacity is returned while children run and reacquired for finalization.
"""


@pytest.mark.usefixtures(isolated_linked_processes.__name__)
class TestDetachedCoordinatorCapacity:
    @pytest.mark.parametrize(
        detached_session.__name__, [{"limit": 1, "nested": True}], indirect=True
    )
    def test_coordinator_parks_and_reacquires_capacity_with_a_single_slot(
        self, detached_session
    ):
        parent = detached_session.case.execution.start_outer()
        started = detached_session.progress.wait_for_started(2)
        admission = next(
            event
            for event in detached_session.case.events.read(
                detached_session.case.locations.parent_dir(parent) / "events.jsonl"
            )
            if event["event"] == "delegation_admitted"
        )
        coordinator = admission["delegation_id"]
        leases = SessionLeaseStore(DelegationDatabase(), time, 10)
        parked = leases.latest(detached_session.case.root, coordinator)

        detached_session.workers.finish()
        detached_session.progress.wait_for_finished(coordinator)

        assert coordinator in started
        assert parked.phase == "parked"
        assert leases.latest(detached_session.case.root, coordinator).delivery == 1
