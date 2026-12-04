"""
solid-name: PathDirectory
solid-category: unit-test
solid-description: Builds a directory of executables that can be placed on a controlled PATH.
"""

import os
from pathlib import Path


class PathDirectory:
    """Holds symlinks and stub executables for one PATH entry."""

    def __init__(self, directory: Path) -> None:
        self._directory = directory
        self._directory.mkdir(parents=True, exist_ok=True)

    @property
    def path(self) -> Path:
        return self._directory

    def link(self, name: str, target: str) -> "PathDirectory":
        (self._directory / name).unlink(missing_ok=True)
        os.symlink(target, self._directory / name)
        return self

    def write_executable(self, name: str, text: str) -> "PathDirectory":
        executable = self._directory / name
        executable.write_text(text)
        executable.chmod(0o755)
        return self
