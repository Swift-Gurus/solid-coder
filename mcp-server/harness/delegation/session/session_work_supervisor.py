"""Coordinates one pass of detached session supervision."""

from pathlib import Path
from typing import Protocol

from harness.delegation.session.session_lease_reading import SessionLeaseReading
from harness.delegation.session.session_lease_reaper import SessionLeaseReaping
from harness.delegation.session.session_owner_settlement import SessionOwnerSettling
from harness.delegation.session.session_work_reading import SessionWorkReading
from harness.delegation.session.session_worker_scheduler import SessionWorkerScheduling

"""
solid-name: SessionWorkAdvancing
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for advancing session work and determining whether supervision should continue.
"""


class SessionWorkAdvancing(Protocol):
    def advance(self, root: Path, project: Path) -> bool: ...


"""
solid-name: SessionWorkSupervisor
solid-category: service
solid-spec: [SPEC-080]
solid-description: Advances project session supervision while outstanding work remains.
"""


class SessionWorkSupervisor(SessionWorkAdvancing):
    def __init__(
        self,
        work: SessionWorkReading,
        leases: SessionLeaseReading,
        owners: SessionOwnerSettling,
        reaper: SessionLeaseReaping,
        scheduler: SessionWorkerScheduling,
    ) -> None:
        self._work = work
        self._leases = leases
        self._owners = owners
        self._reaper = reaper
        self._scheduler = scheduler

    def advance(self, root: Path, project: Path) -> bool:
        self._owners.reconcile_pending(root, project)
        self._reaper.reap(root)
        self._scheduler.dispatch(root, project)
        return bool(self._work.sessions(root) or self._leases.active(root))
