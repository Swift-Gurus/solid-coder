"""Defines the durable closure of a workflow's delegated frontier."""

from pathlib import Path
from typing import Protocol

from harness.delegation.delegation_owner_closure import DelegationOwnerClosure

"""
solid-name: DelegationOwnerClosing
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for closing admissions and settling the current attempts of one owner.
"""


class DelegationOwnerClosing(Protocol):
    def close_owner(
        self, root: Path, run_id: str, outcome: DelegationOwnerClosure
    ) -> None: ...
