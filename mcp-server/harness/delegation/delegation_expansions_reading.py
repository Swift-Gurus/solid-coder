"""Defines read access to completed include expansion and owner closure."""

from pathlib import Path
from typing import Protocol

from harness.delegation.delegation_owner_closure import DelegationOwnerClosure

"""
solid-name: DelegationExpansionsReading
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for observing admitted expansions and the owner status that fences further admissions.
"""


class DelegationExpansionsReading(Protocol):
    def expansions(self, root: Path, run_id: str) -> set[str]: ...

    def closure(self, root: Path, run_id: str) -> DelegationOwnerClosure | None: ...
