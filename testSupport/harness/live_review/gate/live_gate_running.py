"""Contract for running a prepared live gate case."""

from typing import Protocol

"""
solid-name: LiveGateRunning
solid-category: abstraction
solid-spec: [SPEC-039]
solid-description: Contract for running a prepared live gate case.
"""


class LiveGateRunning(Protocol):
    def run(self) -> None: ...
