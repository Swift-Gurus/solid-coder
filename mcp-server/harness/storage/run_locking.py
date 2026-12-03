"""Defines a process-independent lock for a run transition."""

from contextlib import AbstractContextManager
from pathlib import Path
from typing import Protocol

"""
solid-name: RunLocking
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for holding an exclusive lock through one filesystem run transition.
"""


class RunLocking(Protocol):
    def lock(self, file: Path) -> AbstractContextManager[None]: ...
