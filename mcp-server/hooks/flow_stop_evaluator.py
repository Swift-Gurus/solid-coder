"""Adapts a workflow stop decision to the hook response contract."""

from flow_stop_evaluating import FlowStopEvaluating
from flow_transition_checking import FlowTransitionChecking
from hooks.decision.hook_decision import HookDecision

"""
solid-name: FlowStopEvaluator
solid-category: service
solid-description: Evaluates workflow Stop requests.
"""


class FlowStopEvaluator(FlowStopEvaluating):
    def __init__(self, gate: FlowTransitionChecking, run_id: str | None = None) -> None:
        self._gate = gate
        self._run_id = run_id

    def evaluate_stop(self, event: dict) -> HookDecision:
        result = (
            self._gate.evaluate(self._run_id)
            if self._run_id is not None
            else self._gate.evaluate()
        )
        if not result.get("allow", True):
            return HookDecision(
                allow=False, reason=result.get("reason", "Flow run left in_progress.")
            )
        return HookDecision(allow=True)
