"""Defines the wake signal for committed session work."""

from pathlib import Path
from typing import Protocol

"""
solid-name: SessionDispatchSignalling
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for waking project session dispatch once assignments are durable.
"""


class SessionDispatchSignalling(Protocol):
    def wake(self, root: Path, project: Path) -> None: ...
