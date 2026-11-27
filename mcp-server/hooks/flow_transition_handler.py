"""
solid-name: FlowTransitionHandler
solid-category: service
solid-description: Determines whether a flow transition is permitted based on current flow state.
solid-tags: [hook]
"""

import sys
from pathlib import Path

_MCP_DIR = Path(__file__).resolve().parents[1]
if str(_MCP_DIR) not in sys.path:
    sys.path.insert(0, str(_MCP_DIR))

from flow_stop_applicability_checker import FlowStopApplicabilityChecker
from flow_stop_applicability_checking import FlowStopApplicabilityChecking
from flow_stop_evaluating import FlowStopEvaluating
from flow_stop_evaluator import FlowStopEvaluator  # noqa: F401 — existing public import.
from hooks.decision.hook_decision import HookDecision
from hooks.handling.hook_handling import HookHandling

_DEFAULT_APPLICABILITY: FlowStopApplicabilityChecking = FlowStopApplicabilityChecker()


"""
solid-name: FlowTransitionHandler
solid-category: service
solid-description: Determines whether workflow transitions may proceed.
"""


class FlowTransitionHandler(HookHandling):
    """Coordination facade: filters via applicability, then delegates to the evaluator."""

    def __init__(
        self,
        evaluator: FlowStopEvaluating,
        applicability: FlowStopApplicabilityChecking = _DEFAULT_APPLICABILITY,
    ) -> None:
        self._applicability = applicability
        self._evaluator = evaluator

    def should_handle(self, event: dict) -> bool:
        return self._applicability.applies(event)

    def handle(self, event: dict) -> HookDecision:
        return self._evaluator.evaluate_stop(event)
