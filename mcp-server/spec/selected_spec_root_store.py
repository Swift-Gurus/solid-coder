"""Keeps one explicitly selected spec tree per Claude session and project."""

import os
import stat
from hashlib import sha256
from pathlib import Path

from harness.storage.atomic_file_replacing import AtomicFileReplacing

"""
solid-name: SelectedSpecRootStore
solid-category: boundary-adapter
solid-description: Persists the explicit spec root for one trusted project and session identity.
"""


class SelectedSpecRootStore:
    def __init__(
        self, directory: Path, owner: int, writer: AtomicFileReplacing
    ) -> None:
        self._directory = directory
        self._owner = owner
        self._writer = writer

    def record(self, session_id: str, project: Path, root: Path) -> None:
        if not session_id:
            return
        try:
            self._directory.mkdir(mode=0o700, exist_ok=True)
            if self._is_private():
                self._writer.write_replace(
                    self._entry(session_id, project), os.fsencode(root.resolve())
                )
        except (OSError, RuntimeError, ValueError):
            return

    def read(self, session_id: str, project: Path) -> Path | None:
        if not session_id:
            return None
        try:
            if not self._is_private():
                return None
            entry = self._entry(session_id, project)
            metadata = entry.lstat()
            if not stat.S_ISREG(metadata.st_mode) or metadata.st_uid != self._owner:
                return None
            root = Path(os.fsdecode(entry.read_bytes()))
            if root.is_absolute() and root.resolve() == root and root.is_dir():
                return root
        except (OSError, RuntimeError, ValueError):
            return None
        return None

    def clear(self, session_id: str) -> None:
        if not session_id:
            return
        try:
            if self._is_private():
                for entry in self._directory.glob(f"{self._digest(session_id)}-*"):
                    entry.unlink(missing_ok=True)
        except (OSError, ValueError):
            return

    def _is_private(self) -> bool:
        metadata = self._directory.lstat()
        return (
            stat.S_ISDIR(metadata.st_mode)
            and metadata.st_uid == self._owner
            and metadata.st_mode & 0o077 == 0
        )

    def _entry(self, session_id: str, project: Path) -> Path:
        session_key = self._digest(session_id)
        project_key = self._digest(str(project.resolve()))
        return self._directory / f"{session_key}-{project_key}"

    def _digest(self, value: str) -> str:
        return sha256(os.fsencode(value)).hexdigest()
