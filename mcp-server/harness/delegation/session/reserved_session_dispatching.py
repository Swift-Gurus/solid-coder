"""Defines dispatch of a session worker within project capacity."""

from pathlib import Path
from typing import Protocol

from harness.delegation.delegation_record import DelegationRecord

"""
solid-name: ReservedSessionDispatching
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for launching a session worker when the project has available capacity.
"""


class ReservedSessionDispatching(Protocol):
    def launch(self, root: Path, project: Path, record: DelegationRecord) -> None: ...
