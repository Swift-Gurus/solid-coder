"""Defines guarded updates for an existing delegation attempt."""

from pathlib import Path
from typing import Protocol

from harness.delegation.delegation_record import DelegationRecord

"""
solid-name: DelegationTransitionWriting
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for marking provisioned attempts, recording failures, and issuing a new generation.
"""


class DelegationTransitionWriting(Protocol):
    def started(self, root: Path, token: str) -> bool: ...

    def failed(self, root: Path, token: str, reason: str) -> bool: ...

    def retry(self, root: Path, token: str) -> DelegationRecord | None: ...
