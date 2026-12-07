"""Defines rendering of the shim script text."""

from pathlib import Path
from typing import Protocol

"""
solid-name: ShimRendering
solid-category: abstraction
solid-description: Contract for producing the shim script text for a plugin root.
"""


class ShimRendering(Protocol):
    def render(self, plugin_root: Path) -> str: ...
