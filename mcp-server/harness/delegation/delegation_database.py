"""Opens durable, short project-local delegation transactions."""

import sqlite3
from collections.abc import Iterator
from contextlib import AbstractContextManager, contextmanager
from pathlib import Path
from typing import Protocol

"""
solid-name: DelegationDatabaseOpening
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for opening a ready delegation database for short read and write transactions.
"""


class DelegationDatabaseOpening(Protocol):
    def exists(self, root: Path) -> bool: ...

    def open(
        self,
        root: Path,
        *,
        write: bool = False,
    ) -> AbstractContextManager[sqlite3.Connection]: ...


"""
solid-name: DelegationDatabase
solid-category: storage
solid-spec: [SPEC-080]
solid-description: Opens project-local persistence transactions with process-independent transactional locking.
"""


class DelegationDatabase(DelegationDatabaseOpening):
    def exists(self, root: Path) -> bool:
        if not self._path(root).is_file():
            return False
        with self.open(root) as connection:
            return (
                connection.execute(
                    "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'delegations'"
                ).fetchone()
                is not None
            )

    @contextmanager
    def open(self, root: Path, *, write: bool = False) -> Iterator[sqlite3.Connection]:
        path = self._path(root)
        if path.is_symlink():
            raise ValueError("Delegation database must be local to the project")
        if write:
            root.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(path, timeout=10)
        try:
            with connection:
                if write:
                    connection.execute("BEGIN IMMEDIATE")
                    connection.execute(
                        """CREATE TABLE IF NOT EXISTS delegation_expansions (
                            owner_id TEXT NOT NULL,
                            include_coordinate TEXT NOT NULL,
                            PRIMARY KEY (owner_id, include_coordinate)
                        )"""
                    )
                    connection.execute(
                        """CREATE TABLE IF NOT EXISTS delegations (
                            delegation_id TEXT PRIMARY KEY,
                            child_run_id TEXT NOT NULL UNIQUE,
                            owner_id TEXT NOT NULL,
                            assignment_id TEXT NOT NULL,
                            generation INTEGER NOT NULL,
                            status TEXT NOT NULL,
                            record TEXT NOT NULL,
                            UNIQUE (assignment_id, generation)
                        )"""
                    )
                    connection.execute(
                        "CREATE INDEX IF NOT EXISTS delegation_owner ON delegations (owner_id)"
                    )
                    connection.execute(
                        """CREATE TABLE IF NOT EXISTS delegation_closures (
                            owner_id TEXT PRIMARY KEY,
                            status TEXT NOT NULL,
                            reason TEXT NOT NULL
                        )"""
                    )
                    connection.execute(
                        """CREATE TABLE IF NOT EXISTS session_leases (
                            lease_id TEXT PRIMARY KEY,
                            delegation_id TEXT NOT NULL,
                            delivery INTEGER NOT NULL,
                            phase TEXT NOT NULL,
                            deadline REAL NOT NULL,
                            pid INTEGER,
                            receipt TEXT,
                            UNIQUE (delegation_id, delivery)
                        )"""
                    )
                yield connection
        finally:
            connection.close()

    def _path(self, root: Path) -> Path:
        return root / ".delegations.sqlite3"
