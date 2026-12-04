"""Serializes a run transition across independent worker processes."""

from collections.abc import Iterator
from contextlib import contextmanager
from fcntl import LOCK_EX, flock
from pathlib import Path

from harness.storage.run_locking import RunLocking

"""
solid-name: POSIXRunLock
solid-category: storage
solid-spec: [SPEC-080]
solid-description: Holds an exclusive advisory file lock through a run transition.
"""


class POSIXRunLock(RunLocking):
    @contextmanager
    def lock(self, file: Path) -> Iterator[None]:
        with file.open("a") as handle:
            flock(handle, LOCK_EX)
            yield
