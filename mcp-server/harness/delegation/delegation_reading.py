"""Defines project-local lookup of persisted delegation attempts."""

from pathlib import Path
from typing import Protocol

from harness.delegation.delegation_record import DelegationRecord

"""
solid-name: DelegationReading
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for looking up a single delegation attempt or the current attempts owned by one run.
"""


class DelegationReading(Protocol):
    def by_token(self, root: Path, delegation_id: str) -> DelegationRecord | None: ...

    def by_child(self, root: Path, run_id: str) -> DelegationRecord | None: ...

    def owned_by(self, root: Path, parent_id: str) -> list[DelegationRecord]: ...
