"""Defines delivery of one reserved session lease to its worker."""

from pathlib import Path
from typing import Protocol

from harness.delegation.delegation_record import DelegationRecord
from harness.delegation.session.session_lease import SessionLease

"""
solid-name: LinkedSessionDelivering
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for executing a linked workflow session under a reserved lease.
"""


class LinkedSessionDelivering(Protocol):
    def deliver(
        self,
        root: Path,
        project: Path,
        record: DelegationRecord,
        lease: SessionLease,
    ) -> None: ...
