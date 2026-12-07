"""Checks the PATH environment variable for a directory."""

import os
from collections.abc import Mapping
from pathlib import Path

from directory_path_checking import DirectoryPathChecking

"""
solid-name: EnvironmentPathChecker
solid-category: service
solid-description: Answers whether a directory appears in the PATH entries of an environment.
"""


class EnvironmentPathChecker(DirectoryPathChecking):
    def __init__(self, environment: Mapping[str, str]) -> None:
        self._environment = environment

    def contains(self, directory: Path) -> bool:
        wanted = directory.resolve()
        entries = self._environment.get("PATH", "").split(os.pathsep)
        return any(entry and Path(entry).resolve() == wanted for entry in entries)
