"""Applies source-file changes within a test working tree."""

from pathlib import Path

"""
solid-name: WorkingTreeFiles
solid-category: unit-test
solid-description: Writes and removes files belonging to a test working tree.
"""


class WorkingTreeFiles:
    def __init__(self, project_root: Path) -> None:
        self.project_root = project_root

    def write(self, path: str, content: str) -> None:
        (self.project_root / path).write_text(content, encoding="utf-8")

    def remove(self, path: str) -> None:
        (self.project_root / path).unlink()
