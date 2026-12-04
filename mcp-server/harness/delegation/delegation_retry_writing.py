"""Defines generation renewal for failed delegation attempts."""

from pathlib import Path
from typing import Protocol

from harness.delegation.delegation_record import DelegationRecord

"""
solid-name: DelegationRetryWriting
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for issuing a new generation of a current failed delegation.
"""


class DelegationRetryWriting(Protocol):
    def retry(self, root: Path, token: str) -> DelegationRecord | None: ...
