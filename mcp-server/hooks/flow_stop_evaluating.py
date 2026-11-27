"""Contract for evaluating workflow Stop events."""

from typing import Protocol

from hooks.decision.hook_decision import HookDecision

"""
solid-name: FlowStopEvaluating
solid-category: abstraction
solid-description: Contract for deciding workflow Stop requests.
"""


class FlowStopEvaluating(Protocol):
    def evaluate_stop(self, event: dict) -> HookDecision: ...
