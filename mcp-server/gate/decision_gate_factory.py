"""Constructs non-terminating decision-capturing gates."""

from decision_capturing_gate import DecisionCapturingGate
from diagnostics.logging_protocol import Logging
from hook_context_buffer import HookContextBuffer
from review_decision_store import ReviewDecisionStore

"""
solid-name: DecisionGateFactory
solid-category: factory
solid-description: Constructs non-terminating gates that capture authorization decisions.
solid-tags: [hook]
"""


class DecisionGateFactory:
    def create(self, logger: Logging) -> DecisionCapturingGate:
        return DecisionCapturingGate(
            logger=logger,
            decision_store=ReviewDecisionStore(context=HookContextBuffer()),
        )
