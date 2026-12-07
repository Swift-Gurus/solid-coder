"""Defines writing of a shim file."""

from pathlib import Path
from typing import Protocol

"""
solid-name: ShimWriting
solid-category: abstraction
solid-description: Contract for writing executable shim text to a path.
"""


class ShimWriting(Protocol):
    def write(self, path: Path, text: str) -> None: ...
