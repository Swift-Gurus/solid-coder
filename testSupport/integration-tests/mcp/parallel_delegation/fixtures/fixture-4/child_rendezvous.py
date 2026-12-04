"""Synchronizes both live child workflows before either may finish."""

import sys
import time
from pathlib import Path

"""
solid-name: ChildRendezvous
solid-category: test-support
solid-spec: [SPEC-080]
solid-description: Synchronizes competing live child workflows at a bounded completion checkpoint.
"""


class ChildRendezvous:
    def __init__(self, directory: Path, timeout: float) -> None:
        self._directory = directory
        self._timeout = timeout

    def wait(self, child: str, sibling: str) -> None:
        deadline = time.monotonic() + self._timeout
        (self._directory / child).touch()
        while not (self._directory / sibling).is_file():
            if time.monotonic() >= deadline:
                raise TimeoutError(f"{child} reached the checkpoint without {sibling}")
            time.sleep(0.05)


if __name__ == "__main__":
    control, child, sibling = sys.argv[1:]
    ChildRendezvous(Path(control), 25).wait(child, sibling)
    print("{}")
