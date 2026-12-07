"""Defines checking whether a directory is on the executable search path."""

from pathlib import Path
from typing import Protocol

"""
solid-name: DirectoryPathChecking
solid-category: abstraction
solid-description: Contract for answering whether a directory is on the executable search path.
"""


class DirectoryPathChecking(Protocol):
    def contains(self, directory: Path) -> bool: ...
