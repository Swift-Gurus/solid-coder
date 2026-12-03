"""Checks durable delegation ownership before any ordinary Stop processing."""

from typing import Protocol

from harness.delegation.delegation_state_reader import DelegationStateReading
from harness.run.active_run_locating import ActiveRunLocating
from hooks.decision.hook_decision import HookDecision

"""
solid-name: StopDispatching
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for dispatching Stop to its enforcement handlers.
"""


class StopDispatching(Protocol):
    def dispatch(self, event: dict) -> HookDecision: ...


"""
solid-name: DelegationStopDispatcher
solid-category: decorator
solid-spec: [SPEC-080]
solid-description: Denies Stop before transcript and re-entry handling if the run still owns outstanding invocations.
"""


class DelegationStopDispatcher(StopDispatching):
    def __init__(
        self,
        delegate: StopDispatching,
        locator: ActiveRunLocating,
        delegations: DelegationStateReading,
        run_id: str | None,
    ) -> None:
        self._delegate = delegate
        self._locator = locator
        self._delegations = delegations
        self._run_id = run_id

    def dispatch(self, event: dict) -> HookDecision:
        try:
            location = self._locator.locate(self._run_id)
        except (FileNotFoundError, KeyError):
            return self._delegate.dispatch(event)
        state = self._delegations.read(location.run_id)
        if state.outstanding:
            return HookDecision(
                allow=False,
                reason=(
                    f"Workflow {location.run_id} still owns {state.outstanding} delegated "
                    "workflow invocation(s). Call flow_next to reconcile them before stopping."
                ),
            )
        return self._delegate.dispatch(event)
