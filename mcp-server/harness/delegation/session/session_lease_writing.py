"""Defines fencing and receipts written by a session worker."""

from pathlib import Path
from typing import Protocol

"""
solid-name: SessionLeaseWriting
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for registering an exact handoff and retaining its transport receipt after exit.
"""


class SessionLeaseWriting(Protocol):
    def register(self, root: Path, lease_id: str, pid: int) -> bool: ...

    def finish(self, root: Path, lease_id: str, receipt: str | None) -> None: ...
