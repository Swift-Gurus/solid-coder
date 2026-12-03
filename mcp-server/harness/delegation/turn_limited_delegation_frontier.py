"""Fences the delegation frontier when the parent consumes its model-turn budget."""

from dataclasses import replace

from harness.delegation.delegation_frontier import DelegationFrontierAdvancing
from harness.delegation.delegation_frontier_state import DelegationFrontierState
from harness.delegation.delegation_owner_closing import DelegationOwnerClosing
from harness.delegation.delegation_owner_closure import DelegationOwnerClosure
from harness.delegation.delegation_state_reader import DelegationStateReading
from harness.run.active_run_location import ActiveRunLocation
from harness.run.run_snapshot import RunSnapshot
from harness.run.run_timeout_message_building import RunTimeoutMessageBuilding
from harness.run.runs_base_dir_resolving import RunsBaseDirResolving


class TurnLimitedDelegationFrontier(DelegationFrontierAdvancing):
    """
    solid-name: TurnLimitedDelegationFrontier
    solid-category: service
    solid-spec: [SPEC-080]
    solid-description: Enforces the parent workflow's model-turn limit for new delegations.
    """

    def __init__(
        self,
        wrapped: DelegationFrontierAdvancing,
        root: RunsBaseDirResolving,
        closures: DelegationOwnerClosing,
        delegations: DelegationStateReading,
        timeout_messages: RunTimeoutMessageBuilding,
    ) -> None:
        self._wrapped = wrapped
        self._root = root
        self._closures = closures
        self._delegations = delegations
        self._timeout_messages = timeout_messages

    def advance(
        self, owner: ActiveRunLocation, snapshot: RunSnapshot
    ) -> DelegationFrontierState:
        state = snapshot.run_state
        condition = state.workflow_condition_decision
        if (
            state.turn_count < snapshot.flow_def.max_turns
            or not snapshot.invocations
            or state.status != "in_progress"
            or condition is not None
            and not condition.matched
        ):
            return self._wrapped.advance(owner, snapshot)

        unadmitted = {
            invocation.include_coordinate for invocation in snapshot.invocations
        }
        bounded_flow = replace(
            snapshot.flow_def,
            alias_groups=[
                group
                for group in snapshot.flow_def.alias_groups
                if group.alias not in unadmitted
            ],
        )
        outcome = self._wrapped.advance(
            owner, replace(snapshot, flow_def=bounded_flow, invocations=[])
        )
        if not outcome.outstanding:
            self._close_exhausted_owner(owner, snapshot)
        return outcome

    def _close_exhausted_owner(
        self, owner: ActiveRunLocation, snapshot: RunSnapshot
    ) -> None:
        current = self._delegations.read(owner.run_id)
        if (
            current.outstanding
            or current.failure is not None
            or current.closure is not None
        ):
            return
        reason = self._timeout_messages.build(
            snapshot.flow_def, snapshot.run_state, owner.events_path
        )
        self._closures.close_owner(
            self._root.resolve(),
            owner.run_id,
            DelegationOwnerClosure("timed_out", reason),
        )
