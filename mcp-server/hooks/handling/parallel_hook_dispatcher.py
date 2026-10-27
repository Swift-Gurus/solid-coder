"""
solid-name: ParallelHookDispatcher
solid-category: service
solid-description: Executes hooks for an event and combines their decisions into a unified result.
solid-tags: [hook]
"""

from hooks.decision.hook_decision import HookDecision
from hooks.decision.hook_decision_aggregating import DecisionAggregating
from hooks.decision.hook_decision_aggregator import HookDecisionAggregator
from hooks.handling.handler_executing import HandlerExecuting

_DEFAULT_AGGREGATOR: DecisionAggregating = HookDecisionAggregator()


class ParallelHookDispatcher:
    def __init__(
        self,
        executor: HandlerExecuting,
        aggregator: DecisionAggregating = _DEFAULT_AGGREGATOR,
    ) -> None:
        self._executor = executor
        self._aggregator = aggregator

    def dispatch(self, event: dict) -> HookDecision:
        decisions = self._executor.run(event)
        return self._aggregator.aggregate(decisions)
