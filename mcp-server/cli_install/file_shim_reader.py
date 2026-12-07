"""Reads shim files from disk."""

from pathlib import Path

from shim_reading import ShimReading

"""
solid-name: FileShimReader
solid-category: boundary-adapter
solid-description: Reads the text of a shim file from disk, returning None when it does not exist.
"""


class FileShimReader(ShimReading):
    def read(self, path: Path) -> str | None:
        if not path.is_file():
            return None
        return path.read_text(encoding="utf-8", errors="replace")
