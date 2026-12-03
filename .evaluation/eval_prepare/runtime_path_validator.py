"""Validates a runtime.txt entry and returns its Git-visible files."""

from pathlib import Path, PurePosixPath

from eval_prepare.file_listing import FileListing
from eval_prepare.prepare_error import PrepareError


class RuntimePathValidator:
    def __init__(self, repository: Path, listing: FileListing) -> None:
        self._repository = repository.resolve()
        self._listing = listing

    def visible_files(self, entry: str) -> list[str]:
        self._reject_unsafe(entry)
        files = self._listing.list(self._repository, entry)
        if not files:
            raise PrepareError(f"runtime.txt entry '{entry}' has no Git-visible files")
        return files

    def _reject_unsafe(self, entry: str) -> None:
        path = PurePosixPath(entry)
        if path.is_absolute():
            raise PrepareError(f"runtime.txt entry '{entry}' must not be absolute")
        if ".." in path.parts:
            raise PrepareError(f"runtime.txt entry '{entry}' must not contain '..'")
        resolved = (self._repository / entry).resolve()
        if not resolved.is_relative_to(self._repository):
            raise PrepareError(
                f"runtime.txt entry '{entry}' resolves outside the repository"
            )
