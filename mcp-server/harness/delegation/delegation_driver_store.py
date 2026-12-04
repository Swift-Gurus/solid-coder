"""Reads the project-local isolated delegation owners driven by the session."""

import sqlite3
from typing import Protocol

from harness.delegation.delegation_attempt_status import DelegationAttemptStatus
from harness.delegation.delegation_database import DelegationDatabaseOpening
from harness.delegation.delegation_driver_retiring import DelegationDriverRetiring
from harness.delegation.delegation_driver_schema import DelegationDriverSchemaPreparing
from harness.delegation.delegation_retry_policy import DELEGATION_MAX_ATTEMPTS
from harness.run.runs_base_dir_resolving import RunsBaseDirResolving
from harness.session.session_id_reading import SessionIdReading

"""
solid-name: DelegationDrivenOwnersReading
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for finding the current session's isolated delegation owners.
"""


class DelegationDrivenOwnersReading(Protocol):
    def read(self) -> list[str]: ...


"""
solid-name: DelegationDriverRecording
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for associating the current driver session with an isolated delegation owner.
"""


class DelegationDriverRecording(Protocol):
    def record(self, owner_id: str) -> None: ...


"""
solid-name: DelegationDriverStore
solid-category: storage
solid-spec: [SPEC-080]
solid-description: Persists and retires the driver associations of isolated workflow owners.
"""


class DelegationDriverStore(
    DelegationDrivenOwnersReading, DelegationDriverRecording, DelegationDriverRetiring
):
    def __init__(
        self,
        root: RunsBaseDirResolving,
        database: DelegationDatabaseOpening,
        session: SessionIdReading,
        schema: DelegationDriverSchemaPreparing,
        max_attempts: int = DELEGATION_MAX_ATTEMPTS,
    ) -> None:
        self._root = root
        self._database = database
        self._session = session
        self._schema = schema
        self._max_attempts = max_attempts

    def record(self, owner_id: str) -> None:
        session_id = self._session.read_session_id()
        if not session_id:
            return
        with self._database.open(self._root.resolve(), write=True) as connection:
            self._schema.prepare(connection)
            connection.execute(
                """
                INSERT OR IGNORE INTO delegation_drivers
                SELECT :session_id, :owner_id
                WHERE NOT EXISTS (
                    SELECT 1 FROM delegation_closures WHERE owner_id = :owner_id
                ) AND NOT EXISTS (
                    SELECT 1 FROM delegation_retired_owners WHERE owner_id = :owner_id
                )
                """,
                {"session_id": session_id, "owner_id": owner_id},
            )

    def read(self) -> list[str]:
        session_id = self._session.read_session_id()
        root = self._root.resolve()
        if not session_id or not self._database.exists(root):
            return []
        with self._database.open(root) as connection:
            if (
                connection.execute(
                    "SELECT 1 FROM sqlite_master "
                    "WHERE type = 'table' AND name = 'delegation_drivers'"
                ).fetchone()
                is None
            ):
                return []
            rows = self._outstanding_owners(
                connection,
                "SELECT owner_id FROM delegation_drivers WHERE session_id = :session_id",
                {"session_id": session_id},
            )
            return [owner_id for (owner_id,) in rows]

    def retire(self, owner_id: str) -> None:
        root = self._root.resolve()
        try:
            if not self._database.exists(root):
                return
            with self._database.open(root, write=True) as connection:
                parameters = {"owner_id": owner_id}
                if (
                    self._outstanding_owners(
                        connection, "SELECT :owner_id AS owner_id", parameters
                    ).fetchone()
                    is not None
                ):
                    return
                self._schema.prepare(connection)
                connection.execute(
                    """
                    INSERT OR IGNORE INTO delegation_retired_owners
                    SELECT :owner_id WHERE EXISTS (
                        SELECT 1 FROM delegation_drivers WHERE owner_id = :owner_id
                    ) OR EXISTS (
                        SELECT 1 FROM delegations WHERE owner_id = :owner_id
                    )
                    """,
                    parameters,
                )
                connection.execute(
                    "DELETE FROM delegation_drivers WHERE owner_id = :owner_id",
                    parameters,
                )
        except sqlite3.OperationalError as error:
            if getattr(error, "sqlite_errorcode", 0) & 0xFF not in (
                sqlite3.SQLITE_BUSY,
                sqlite3.SQLITE_LOCKED,
            ):
                raise

    def _outstanding_owners(
        self,
        connection: sqlite3.Connection,
        candidates: str,
        parameters: dict[str, str],
    ) -> sqlite3.Cursor:
        return connection.execute(
            f"""
            SELECT owners.owner_id FROM ({candidates}) AS owners
            WHERE NOT EXISTS (
                SELECT 1 FROM delegation_closures WHERE owner_id = owners.owner_id
            ) AND EXISTS (
                SELECT 1 FROM delegations AS active
                WHERE active.owner_id = owners.owner_id
                  AND (
                    active.status IN (:queued, :started)
                    OR (active.status = :failed AND active.generation < :max_attempts)
                  )
                  AND NOT EXISTS (
                    SELECT 1 FROM delegations AS newer
                    WHERE newer.assignment_id = active.assignment_id
                      AND newer.generation > active.generation
                  )
            )
            ORDER BY owners.owner_id
            """,
            {
                **parameters,
                "queued": DelegationAttemptStatus.QUEUED,
                "started": DelegationAttemptStatus.STARTED,
                "failed": DelegationAttemptStatus.FAILED,
                "max_attempts": self._max_attempts,
            },
        )
