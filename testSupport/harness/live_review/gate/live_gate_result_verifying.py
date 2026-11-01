"""Contract for verifying a completed gate request."""

from subprocess import CompletedProcess
from typing import Protocol

"""
solid-name: LiveGateResultVerifying
solid-category: abstraction
solid-spec: [SPEC-039]
solid-description: Contract for verifying a completed gate request.
"""


class LiveGateResultVerifying(Protocol):
    def verify(self, completed: CompletedProcess[str]) -> None: ...
