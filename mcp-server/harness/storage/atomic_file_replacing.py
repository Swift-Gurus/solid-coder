"""Defines replacing one durable file without exposing a partial write."""

from pathlib import Path
from typing import Protocol

"""
solid-name: AtomicFileReplacing
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for publishing complete file contents through atomic replacement.
"""


class AtomicFileReplacing(Protocol):
    def write_replace(self, path: Path, content: bytes) -> None: ...
