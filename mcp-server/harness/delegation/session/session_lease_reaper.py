"""Finishes lease reservations and worker processes that are no longer live."""

from collections.abc import Callable
from pathlib import Path
from typing import Protocol

from harness.delegation.session.session_lease_reading import SessionLeaseReading
from harness.delegation.session.session_lease_writing import SessionLeaseWriting

"""
solid-name: SessionLeaseReaping
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for releasing expired or abandoned session leases.
"""


class SessionLeaseReaping(Protocol):
    def reap(self, root: Path) -> None: ...


"""
solid-name: SessionLeaseReaper
solid-category: service
solid-spec: [SPEC-080]
solid-description: Checks registration deadlines and process liveness before recording lost handoffs.
"""


class SessionLeaseReaper(SessionLeaseReaping):
    def __init__(
        self,
        leases: SessionLeaseReading,
        receipts: SessionLeaseWriting,
        clock: Callable[[], float],
        live: Callable[[int], bool],
    ) -> None:
        self._leases = leases
        self._receipts = receipts
        self._clock = clock
        self._live = live

    def reap(self, root: Path) -> None:
        for lease in self._leases.active(root):
            if lease.phase == "reserved" and self._clock() >= lease.deadline:
                self._receipts.finish(
                    root, lease.lease_id, "Worker did not register its handoff"
                )
            elif lease.pid is not None and not self._live(lease.pid):
                self._receipts.finish(
                    root, lease.lease_id, "Worker exited before recording its receipt"
                )
