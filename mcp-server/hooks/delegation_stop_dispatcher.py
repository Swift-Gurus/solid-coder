"""Checks durable delegation ownership before any ordinary Stop processing."""

from typing import Protocol

from harness.delegation.delegation_driver_store import DelegationDrivenOwnersReading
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
solid-description: Prevents Stop while the current session owns unsettled workflow delegations.
"""


class DelegationStopDispatcher(StopDispatching):
    def __init__(
        self,
        delegate: StopDispatching,
        locator: ActiveRunLocating,
        delegations: DelegationStateReading,
        driven_owners: DelegationDrivenOwnersReading,
        run_id: str | None,
    ) -> None:
        self._delegate = delegate
        self._locator = locator
        self._delegations = delegations
        self._driven_owners = driven_owners
        self._run_id = run_id

    def dispatch(self, event: dict) -> HookDecision:
        owners = self._driven_owners.read() if self._run_id is None else []
        try:
            owners.insert(0, self._locator.locate(self._run_id).run_id)
        except (FileNotFoundError, KeyError):
            pass
        for owner in dict.fromkeys(owners):
            state = self._delegations.read(owner)
            if state.outstanding:
                return HookDecision(
                    allow=False,
                    reason=(
                        f"Workflow {owner} still owns {state.outstanding} delegated "
                        "workflow invocation(s). Call flow_next to reconcile them before stopping."
                    ),
                )
        return self._delegate.dispatch(event)
