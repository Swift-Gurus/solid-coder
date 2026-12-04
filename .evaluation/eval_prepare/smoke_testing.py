"""Verifies a prepared environment directory works."""

from pathlib import Path
from typing import Protocol

"""
solid-name: SmokeTesting
solid-category: abstraction
solid-description: Contract for verifying that a prepared environment can run its workload.
"""


class SmokeTesting(Protocol):
    def run(self, context: Path) -> None: ...
