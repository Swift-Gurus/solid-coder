"""Contract for verifying live gate execution evidence."""

from typing import Protocol

from testSupport.harness.evidence.live_gate_event import LiveGateEvent

"""
solid-name: LiveGateEventsVerifying
solid-category: abstraction
solid-spec: [SPEC-039]
solid-description: Contract for verifying live gate execution evidence.
"""


class LiveGateEventsVerifying(Protocol):
    def verify(self, events: list[LiveGateEvent]) -> None: ...
