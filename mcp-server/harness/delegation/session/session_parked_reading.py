from pathlib import Path
from typing import Protocol

"""
solid-name: SessionParkedReading
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for checking whether a linked workflow has yielded its session slot.
"""


class SessionParkedReading(Protocol):
    def is_parked(self, root: Path, run_id: str) -> bool: ...
