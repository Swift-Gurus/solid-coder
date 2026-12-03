"""Defines slot reservation and parking for workflow sessions."""

from pathlib import Path
from typing import Protocol

from harness.delegation.session.session_lease import SessionLease

"""
solid-name: SessionScheduling
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for reserving a project worker slot and transferring session occupancy while it waits.
"""


class SessionScheduling(Protocol):
    def reserve(
        self, root: Path, delegation_id: str, limit: int
    ) -> SessionLease | None: ...

    def park(self, root: Path, run_id: str) -> None: ...

    def acquire(self, root: Path, run_id: str, limit: int) -> bool: ...
