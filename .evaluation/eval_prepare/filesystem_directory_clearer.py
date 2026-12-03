"""Removes directories on the local filesystem."""

import shutil
from pathlib import Path

from eval_prepare.directory_clearing import DirectoryClearing

"""
solid-name: FilesystemDirectoryClearer
solid-category: crud
solid-description: Removes a directory tree from the local disk, tolerating its absence.
"""


class FilesystemDirectoryClearer(DirectoryClearing):
    def clear(self, destination: Path) -> None:
        shutil.rmtree(destination, ignore_errors=True)
