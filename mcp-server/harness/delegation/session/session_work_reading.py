"""Defines project-scoped discovery of session-owned workflow attempts."""

from pathlib import Path
from typing import Protocol

from harness.delegation.delegation_record import DelegationRecord

"""
solid-name: SessionWorkReading
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for discovering active session work in the project's durable journal.
"""


class SessionWorkReading(Protocol):
    def active_sessions(self, root: Path) -> list[DelegationRecord]: ...
