"""Defines inspection of existing shim script text."""

from typing import Protocol

"""
solid-name: ShimInspecting
solid-category: abstraction
solid-description: Contract for recognising a generated shim and reading the plugin root it records.
"""


class ShimInspecting(Protocol):
    def is_ours(self, text: str) -> bool: ...

    def recorded_root(self, text: str) -> str | None: ...
