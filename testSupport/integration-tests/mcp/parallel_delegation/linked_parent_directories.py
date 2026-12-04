from pathlib import Path
from typing import Protocol

"""
solid-name: LinkedParentLocating
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for locating persisted files of a linked workflow owner.
"""


class LinkedParentLocating(Protocol):
    def parent_dir(self, parent_id: str) -> Path: ...


"""
solid-name: LinkedParentDirectories
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Finds the persisted run directory of an ordinary or isolated owner.
"""


class LinkedParentDirectories(LinkedParentLocating):
    def __init__(self, root: Path, isolated: bool) -> None:
        self._root = root
        self._isolated = isolated

    def parent_dir(self, parent_id: str) -> Path:
        runs = self._root / "subagents" if self._isolated else self._root
        return runs / parent_id
