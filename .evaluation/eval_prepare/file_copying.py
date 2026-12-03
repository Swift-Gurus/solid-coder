"""Copies a file into a destination tree."""

from pathlib import Path
from typing import Protocol

"""
solid-name: FileCopying
solid-category: abstraction
solid-description: Contract for copying one file to a target location.
"""


class FileCopying(Protocol):
    def copy(self, source: Path, target: Path) -> None: ...
