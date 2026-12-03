"""Copies files on the local filesystem."""

import shutil
from pathlib import Path

from eval_prepare.file_copying import FileCopying

"""
solid-name: FilesystemFileCopier
solid-category: crud
solid-description: Copies a file to a target location, preparing the target location when it is missing.
"""


class FilesystemFileCopier(FileCopying):
    def copy(self, source: Path, target: Path) -> None:
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
