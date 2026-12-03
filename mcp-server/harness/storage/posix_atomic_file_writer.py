"""
solid-name: POSIXAtomicFileWriter
solid-category: service
solid-spec: [SPEC-031]
solid-description: Atomically writes content to a file, raising an error if the file already exists.
"""

from __future__ import annotations

import os
from pathlib import Path
from tempfile import NamedTemporaryFile


class POSIXAtomicFileWriter:
    def write_exclusive(self, path: Path, content: bytes) -> None:
        fd = os.open(str(path), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
        try:
            os.write(fd, content)
        finally:
            os.close(fd)

    def write_replace(self, path: Path, content: bytes) -> None:
        with NamedTemporaryFile(dir=path.parent, delete=False) as temp:
            staged = Path(temp.name)
            try:
                temp.write(content)
                temp.flush()
                os.fsync(temp.fileno())
                os.replace(staged, path)
            finally:
                staged.unlink(missing_ok=True)
