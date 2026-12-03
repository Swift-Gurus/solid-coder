"""Parks waiting workflow coordinators and admits later productive turns."""

from collections.abc import Callable
from typing import Protocol

from harness.delegation.session.session_lease_reading import SessionLeaseReading
from harness.delegation.session.session_scheduling import SessionScheduling
from harness.run.runs_base_dir_resolving import RunsBaseDirResolving

"""
solid-name: SessionCapacityControlling
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for yielding and recovering a waiting coordinator's productive worker capacity.
"""


class SessionCapacityControlling(Protocol):
    def park(self, run_id: str) -> None: ...

    def acquire(self, run_id: str) -> bool: ...

    def is_parked(self, run_id: str) -> bool: ...


"""
solid-name: SessionCapacityController
solid-category: service
solid-spec: [SPEC-080]
solid-description: Applies the project session cap to the productive turns of a workflow with delegated children.
"""


class SessionCapacityController(SessionCapacityControlling):
    def __init__(
        self,
        root: RunsBaseDirResolving,
        sessions: SessionScheduling,
        leases: SessionLeaseReading,
        limit: Callable[[], int],
    ) -> None:
        self._root = root
        self._sessions = sessions
        self._leases = leases
        self._limit = limit

    def park(self, run_id: str) -> None:
        self._sessions.park(self._root.resolve(), run_id)

    def acquire(self, run_id: str) -> bool:
        return self._sessions.acquire(self._root.resolve(), run_id, self._limit())

    def is_parked(self, run_id: str) -> bool:
        return self._leases.is_parked(self._root.resolve(), run_id)
