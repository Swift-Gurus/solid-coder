"""Releases an isolated reviewer after a client-observed MCP failure."""

from codex_flow_failure_reading import CodexFlowFailureReading
from flow_stop_evaluating import FlowStopEvaluating
from hooks.decision.hook_decision import HookDecision

"""
solid-name: IsolatedFlowStopEvaluator
solid-category: decorator
solid-description: Allows reviewers to stop after the native client reports a fatal flow tool failure.
"""


class IsolatedFlowStopEvaluator(FlowStopEvaluating):
    def __init__(
        self,
        evaluator: FlowStopEvaluating,
        failures: CodexFlowFailureReading,
        run_id: str,
    ) -> None:
        self._evaluator = evaluator
        self._failures = failures
        self._run_id = run_id

    def evaluate_stop(self, event: dict) -> HookDecision:
        path = event.get("transcript_path")
        if (
            isinstance(path, str)
            and path
            and self._failures.has_failure(path, self._run_id)
        ):
            return HookDecision(allow=True)
        return self._evaluator.evaluate_stop(event)
