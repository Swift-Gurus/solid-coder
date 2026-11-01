"""Contract for verifying persisted live gate findings."""

from pathlib import Path
from typing import Protocol

"""
solid-name: LiveGateFindingsVerifying
solid-category: abstraction
solid-spec: [SPEC-039]
solid-description: Contract for verifying persisted live gate findings.
"""


class LiveGateFindingsVerifying(Protocol):
    def verify(self, directory: Path, denial: str) -> None: ...

    def verify_legacy(self) -> None: ...
