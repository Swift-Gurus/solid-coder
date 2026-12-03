"""Reads the project-local isolated delegation owners driven by the session."""

from typing import Protocol

from harness.delegation.delegation_database import DelegationDatabaseOpening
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
solid-description: Persists isolated delegation ownership for a project's driver sessions.
"""


class DelegationDriverStore(DelegationDrivenOwnersReading, DelegationDriverRecording):
    def __init__(
        self,
        root: RunsBaseDirResolving,
        database: DelegationDatabaseOpening,
        session: SessionIdReading,
    ) -> None:
        self._root = root
        self._database = database
        self._session = session

    def record(self, owner_id: str) -> None:
        session_id = self._session.read_session_id()
        if session_id:
            with self._database.open(self._root.resolve(), write=True) as connection:
                connection.execute(
                    """CREATE TABLE IF NOT EXISTS delegation_drivers (
                        session_id TEXT NOT NULL,
                        owner_id TEXT NOT NULL,
                        PRIMARY KEY (session_id, owner_id)
                    )"""
                )
                connection.execute(
                    "INSERT OR IGNORE INTO delegation_drivers VALUES (?, ?)",
                    (session_id, owner_id),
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
            rows = connection.execute(
                "SELECT owner_id FROM delegation_drivers WHERE session_id = ?",
                (session_id,),
            )
            return [owner_id for (owner_id,) in rows]
