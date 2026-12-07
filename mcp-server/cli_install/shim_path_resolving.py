"""Defines resolution of the shim location."""

from pathlib import Path
from typing import Protocol

"""
solid-name: ShimPathResolving
solid-category: abstraction
solid-description: Contract for resolving the absolute path where the shim lives.
"""


class ShimPathResolving(Protocol):
    def resolve(self) -> Path: ...
