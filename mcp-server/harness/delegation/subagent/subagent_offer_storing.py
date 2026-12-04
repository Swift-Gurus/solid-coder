"""Defines durable capacity-limited native offers and correlated failure reports."""

from pathlib import Path
from typing import Protocol

from harness.delegation.delegation_record import DelegationRecord

"""
solid-name: SubagentOfferStoring
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for reserving native offers and recording a failed launch before claim.
"""


class SubagentOfferStoring(Protocol):
    def offer(
        self, root: Path, owner_id: str, limit: int | None
    ) -> list[DelegationRecord]: ...

    def reject_offer(
        self,
        root: Path,
        owner_id: str,
        token: str,
        reason: str,
        *,
        require_offer: bool = True,
    ) -> bool: ...
