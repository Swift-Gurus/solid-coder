"""Contract for verifying live review protocol completion."""

from typing import Protocol

"""
solid-name: LiveGateProtocolVerifying
solid-category: abstraction
solid-spec: [SPEC-039]
solid-description: Contract for verifying live review protocol completion.
"""


class LiveGateProtocolVerifying(Protocol):
    def verify(self) -> None: ...
