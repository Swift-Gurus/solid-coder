"""Removes a directory tree."""

from pathlib import Path
from typing import Protocol

"""
solid-name: DirectoryClearing
solid-category: abstraction
solid-description: Contract for removing a directory and everything inside it.
"""


class DirectoryClearing(Protocol):
    def clear(self, destination: Path) -> None: ...
