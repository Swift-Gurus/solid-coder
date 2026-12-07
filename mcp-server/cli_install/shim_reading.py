"""Defines reading of an existing shim file."""

from pathlib import Path
from typing import Protocol

"""
solid-name: ShimReading
solid-category: abstraction
solid-description: Contract for reading the text of a shim file when it exists.
"""


class ShimReading(Protocol):
    def read(self, path: Path) -> str | None: ...
