"""Contract for integration Stop requests."""

from pathlib import Path
from typing import Protocol

"""
solid-name: StopCalling
solid-category: abstraction
solid-description: Contract for evaluating workflow stop requests.
"""


class StopCalling(Protocol):
    def stop(
        self, run_id: str | None, repeated: bool = False, transcript: Path | None = None
    ) -> dict: ...
