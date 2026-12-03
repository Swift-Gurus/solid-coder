"""Reserves a bounded session slot and launches the exact reserved delivery."""

from pathlib import Path

from harness.delegation.delegation_failure_handler import DelegationFailureHandling
from harness.delegation.delegation_record import DelegationRecord
from harness.delegation.session.reserved_session_dispatching import (
    ReservedSessionDispatching,
)
from harness.delegation.session.session_lease_writing import SessionLeaseWriting
from harness.delegation.session.session_scheduling import SessionScheduling
from harness.delegation.session.session_worker_launching import SessionWorkerLaunching

"""
solid-name: ReservedSessionDispatch
solid-category: service
solid-spec: [SPEC-080]
solid-description: Reserves session capacity, dispatches the worker, and records any launch failure.
"""


class ReservedSessionDispatch(ReservedSessionDispatching):
    def __init__(
        self,
        scheduling: SessionScheduling,
        leases: SessionLeaseWriting,
        launcher: SessionWorkerLaunching,
        failures: DelegationFailureHandling,
        capacity: int,
    ) -> None:
        self._scheduling = scheduling
        self._leases = leases
        self._launcher = launcher
        self._failures = failures
        self._capacity = capacity

    def launch(self, root: Path, project: Path, record: DelegationRecord) -> None:
        lease = self._scheduling.reserve(
            root, record.attempt.delegation_id, self._capacity
        )
        if lease is None:
            return
        try:
            self._launcher.launch(root, project, record, lease)
        except OSError as error:
            reason = f"Could not start session worker: {error}"
            self._leases.finish(root, lease.lease_id, reason)
            self._failures.fail(root, record, reason)
