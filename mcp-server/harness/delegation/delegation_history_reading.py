"""Defines audit-history lookup for an owning workflow run."""

from pathlib import Path
from typing import Protocol

from harness.delegation.delegation_record import DelegationRecord

"""
solid-name: DelegationHistoryReading
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for reading all attempts owned by a run for audit recovery.
"""


class DelegationHistoryReading(Protocol):
    def history(self, root: Path, parent_id: str) -> list[DelegationRecord]: ...
