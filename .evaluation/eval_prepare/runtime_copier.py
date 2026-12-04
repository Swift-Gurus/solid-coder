"""Copies the Git-visible files of listed paths into a runtime directory."""

from pathlib import Path

from eval_prepare.directory_clearing import DirectoryClearing
from eval_prepare.file_copying import FileCopying
from eval_prepare.runtime_path_validator import RuntimePathValidator

"""
solid-name: RuntimeCopier
solid-category: crud
solid-description: Copies the validated version-controlled files of listed paths into a destination directory.
"""


class RuntimeCopier:
    def __init__(
        self,
        validator: RuntimePathValidator,
        clearer: DirectoryClearing,
        files: FileCopying,
    ) -> None:
        self._validator = validator
        self._clearer = clearer
        self._files = files

    def copy(self, repository: Path, entries: list[str], destination: Path) -> None:
        planned = [self._validator.visible_files(entry) for entry in entries]
        self._clearer.clear(destination)
        for names in planned:
            for name in names:
                self._files.copy(repository / name, destination / name)
