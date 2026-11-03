"""Defines verification of a selected live protocol scenario."""

from typing import Protocol

"""
solid-name: LiveProtocolChecking
solid-category: abstraction
solid-spec: [SPEC-077]
solid-description: Contract for verifying a selected live protocol scenario.
"""


class LiveProtocolChecking(Protocol):
    def verify(self, scenario: str) -> None: ...
