"""Writes shim files atomically."""

import os
import tempfile
from pathlib import Path

from shim_writing import ShimWriting

"""
solid-name: AtomicShimWriter
solid-category: boundary-adapter
solid-description: Writes executable shim text through a same-directory temporary file and an atomic replace.
"""


class AtomicShimWriter(ShimWriting):
    def __init__(self, mode: int) -> None:
        self._mode = mode

    def write(self, path: Path, text: str) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        descriptor, temporary = tempfile.mkstemp(dir=path.parent, prefix=".shim-")
        try:
            with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
                handle.write(text)
            os.chmod(temporary, self._mode)
            os.replace(temporary, path)
        except BaseException:
            Path(temporary).unlink(missing_ok=True)
            raise
