"""Applies atomic session handoffs and project-wide capacity constraints."""

import sqlite3
from collections.abc import Callable
from pathlib import Path
from uuid import uuid4

from harness.delegation.delegation_database import DelegationDatabaseOpening
from harness.delegation.session.session_lease import SessionLease
from harness.delegation.session.session_lease_reading import SessionLeaseReading
from harness.delegation.session.session_lease_writing import SessionLeaseWriting
from harness.delegation.session.session_scheduling import SessionScheduling

"""
solid-name: SessionLeaseStore
solid-category: storage
solid-spec: [SPEC-080]
solid-description: Serializes session receipt, reservation, worker registration, and productive slot occupancy.
"""


class SessionLeaseStore(SessionScheduling, SessionLeaseWriting, SessionLeaseReading):
    def __init__(
        self,
        database: DelegationDatabaseOpening,
        clock: Callable[[], float],
        registration_timeout: float,
    ) -> None:
        self._database = database
        self._clock = clock
        self._registration_timeout = registration_timeout

    def reserve(
        self, root: Path, delegation_id: str, limit: int
    ) -> SessionLease | None:
        with self._database.open(root, write=True) as connection:
            prior = self._latest(connection, delegation_id)
            if (
                (prior is not None and prior.phase != "finished")
                or self._occupied(connection) >= limit
                or not self._is_available(connection, delegation_id)
            ):
                return None
            lease = SessionLease(
                uuid4().hex,
                delegation_id,
                1 if prior is None else prior.delivery + 1,
                "reserved",
                self._clock() + self._registration_timeout,
                None,
                None,
            )
            connection.execute(
                "INSERT INTO session_leases VALUES (?, ?, ?, ?, ?, ?, ?)",
                (
                    lease.lease_id,
                    lease.delegation_id,
                    lease.delivery,
                    lease.phase,
                    lease.deadline,
                    lease.pid,
                    lease.receipt,
                ),
            )
            return lease

    def register(self, root: Path, lease_id: str, pid: int) -> bool:
        with self._database.open(root, write=True) as connection:
            updated = connection.execute(
                """
                UPDATE session_leases SET phase = 'running', pid = ?
                WHERE lease_id = ? AND phase = 'reserved' AND deadline > ?
                  AND delegation_id IN (
                    SELECT delegation_id FROM delegations WHERE status IN ('queued', 'started')
                  )
                """,
                (pid, lease_id, self._clock()),
            )
            return updated.rowcount == 1

    def finish(self, root: Path, lease_id: str, receipt: str | None) -> None:
        with self._database.open(root, write=True) as connection:
            connection.execute(
                """
                UPDATE session_leases SET phase = 'finished', receipt = ?
                WHERE lease_id = ? AND phase != 'finished'
                """,
                (receipt, lease_id),
            )

    def park(self, root: Path, run_id: str) -> None:
        if not self._database.exists(root):
            return
        with self._database.open(root, write=True) as connection:
            connection.execute(
                """
                UPDATE session_leases SET phase = 'parked'
                WHERE phase = 'running' AND delegation_id IN (
                    SELECT delegation_id FROM delegations WHERE child_run_id = ?
                )
                """,
                (run_id,),
            )

    def acquire(self, root: Path, run_id: str, limit: int) -> bool:
        if not self._database.exists(root):
            return True
        with self._database.open(root, write=True) as connection:
            parked = self._parked(connection, run_id)
            if parked is None:
                return True
            if self._occupied(connection) >= limit:
                return False
            connection.execute(
                "UPDATE session_leases SET phase = 'running' WHERE lease_id = ?", parked
            )
            return True

    def active(self, root: Path) -> list[SessionLease]:
        if not self._database.exists(root):
            return []
        with self._database.open(root) as connection:
            return [
                SessionLease(*row)
                for row in connection.execute(
                    "SELECT * FROM session_leases WHERE phase != 'finished'"
                )
            ]

    def latest(self, root: Path, delegation_id: str) -> SessionLease | None:
        if not self._database.exists(root):
            return None
        with self._database.open(root) as connection:
            return self._latest(connection, delegation_id)

    def is_parked(self, root: Path, run_id: str) -> bool:
        if not self._database.exists(root):
            return False
        with self._database.open(root) as connection:
            return self._parked(connection, run_id) is not None

    def _parked(self, connection: sqlite3.Connection, run_id: str) -> tuple | None:
        return connection.execute(
            """
            SELECT lease_id FROM session_leases
            WHERE phase = 'parked' AND delegation_id IN (
                SELECT delegation_id FROM delegations WHERE child_run_id = ?
            )
            """,
            (run_id,),
        ).fetchone()

    def _latest(
        self, connection: sqlite3.Connection, delegation_id: str
    ) -> SessionLease | None:
        row = connection.execute(
            "SELECT * FROM session_leases WHERE delegation_id = ? ORDER BY delivery DESC LIMIT 1",
            (delegation_id,),
        ).fetchone()
        return SessionLease(*row) if row is not None else None

    def _occupied(self, connection: sqlite3.Connection) -> int:
        return connection.execute(
            "SELECT COUNT(*) FROM session_leases WHERE phase IN ('reserved', 'running')"
        ).fetchone()[0]

    def _is_available(self, connection: sqlite3.Connection, delegation_id: str) -> bool:
        return (
            connection.execute(
                "SELECT 1 FROM delegations WHERE delegation_id = ? AND status IN ('queued', 'started')",
                (delegation_id,),
            ).fetchone()
            is not None
        )
