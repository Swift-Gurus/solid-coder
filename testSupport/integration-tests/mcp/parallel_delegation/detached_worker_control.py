"""Signals configured detached workers from the test driver."""

from pathlib import Path

"""
solid-name: DetachedWorkerControl
solid-category: test-support
solid-spec: [SPEC-080]
solid-description: Signals detached workflow workers to complete under controlled test conditions.
"""


class DetachedWorkerControl:
    def __init__(self, control: Path) -> None:
        self._control = control

    def release(self, token: str) -> None:
        (self._control / f"{token}.release").touch()

    def lose_receipt(self, token: str) -> None:
        (self._control / f"{token}.lose-receipt").touch()

    def finish(self) -> None:
        (self._control / "finish-all").touch()
