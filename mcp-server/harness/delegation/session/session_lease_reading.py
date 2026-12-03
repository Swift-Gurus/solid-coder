"""Defines supervisor access to active handoffs and their deliveries."""

from pathlib import Path
from typing import Protocol

from harness.delegation.session.session_lease import SessionLease

"""
solid-name: SessionLeaseReading
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for recovering active leases and inspecting the latest transport delivery of a workflow assignment.
"""


class SessionLeaseReading(Protocol):
    def active(self, root: Path) -> list[SessionLease]: ...

    def latest(self, root: Path, delegation_id: str) -> SessionLease | None: ...

    def is_parked(self, root: Path, run_id: str) -> bool: ...
