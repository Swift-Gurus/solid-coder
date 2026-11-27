"""Contract for workflow stop decisions."""

from typing import Protocol

"""
solid-name: FlowTransitionChecking
solid-category: abstraction
solid-description: Contract for evaluating whether a workflow may stop.
"""


class FlowTransitionChecking(Protocol):
    def evaluate(self, run_id: str | None = None) -> dict: ...
