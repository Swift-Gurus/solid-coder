"""Defines how a newly failed delegation advances."""

from pathlib import Path
from typing import Protocol

from harness.delegation.delegation_record import DelegationRecord

"""
solid-name: DelegationFailureHandling
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for handling a new delegation failure.
"""


class DelegationFailureHandling(Protocol):
    def fail(self, root: Path, record: DelegationRecord, reason: str) -> None: ...
