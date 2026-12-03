"""Defines the transport-only result of driving one linked workflow session."""

from pathlib import Path
from typing import Protocol

from harness.delegation.delegation_record import DelegationRecord

"""
solid-name: LinkedSessionRunning
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for driving a linked workflow through its configured worker session and returning transport evidence.
"""


class LinkedSessionRunning(Protocol):
    def run(
        self, project: Path, record: DelegationRecord, prompt: str
    ) -> str | None: ...
