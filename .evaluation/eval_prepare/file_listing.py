"""Lists the files of a repository path that are visible to Git."""

from pathlib import Path
from typing import Protocol


class FileListing(Protocol):
    def list(self, repository: Path, path: str) -> list[str]: ...
