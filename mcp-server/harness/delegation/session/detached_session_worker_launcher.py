"""Starts the independent wrapper for a reserved session handoff."""

from pathlib import Path

from harness.delegation.delegation_record import DelegationRecord
from harness.delegation.session.detached_session_process_spawner import (
    DetachedSessionProcessSpawning,
)
from harness.delegation.session.session_lease import SessionLease
from harness.delegation.session.session_worker_launching import SessionWorkerLaunching

"""
solid-name: DetachedSessionWorkerLauncher
solid-category: service
solid-spec: [SPEC-080]
solid-description: Gives one detached worker the exact lease and delegation identity it must register.
"""


class DetachedSessionWorkerLauncher(SessionWorkerLaunching):
    def __init__(self, processes: DetachedSessionProcessSpawning) -> None:
        self._processes = processes

    def launch(
        self,
        root: Path,
        project: Path,
        record: DelegationRecord,
        lease: SessionLease,
    ) -> None:
        self._processes.spawn(
            root, project, ["work", record.attempt.delegation_id, lease.lease_id]
        )
