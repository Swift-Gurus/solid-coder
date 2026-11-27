"""Contract for selecting workflow Stop events."""

from typing import Protocol

"""
solid-name: FlowStopApplicabilityChecking
solid-category: abstraction
solid-description: Contract for selecting applicable workflow Stop requests.
"""


class FlowStopApplicabilityChecking(Protocol):
    def applies(self, event: dict) -> bool: ...
