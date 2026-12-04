"""Defines transaction-local reads of an owning workflow's boundary."""

import sqlite3
from typing import Protocol

from harness.delegation.delegation_owner_closure import DelegationOwnerClosure

"""
solid-name: DelegationOwnerRecordsReading
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for reading the admitted coordinates and closure of a single owner.
"""


class DelegationOwnerRecordsReading(Protocol):
    def expansions_in(
        self, connection: sqlite3.Connection, run_id: str
    ) -> set[str]: ...

    def closure_in(
        self, connection: sqlite3.Connection, run_id: str
    ) -> DelegationOwnerClosure | None: ...
