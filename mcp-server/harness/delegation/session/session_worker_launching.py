"""Defines handoff of one reserved session slot to its worker."""

from pathlib import Path
from typing import Protocol

from harness.delegation.delegation_record import DelegationRecord
from harness.delegation.session.session_lease import SessionLease

"""
solid-name: SessionWorkerLaunching
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for starting the wrapper that owns a reserved linked-session delivery.
"""


class SessionWorkerLaunching(Protocol):
    def launch(
        self,
        root: Path,
        project: Path,
        record: DelegationRecord,
        lease: SessionLease,
    ) -> None: ...
