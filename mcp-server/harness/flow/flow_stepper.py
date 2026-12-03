from functools import partial

from harness.delegation.parallel_delegation_waiter import ParallelDelegationWaiting
from harness.delegation.subagent.subagent_launch_failure import SubagentLaunchFailure
from harness.flow.flow_next_result import FlowNextResult
from harness.flow.flow_step_entry import FlowStepEntering
from harness.flow.flow_stepping import FlowStepping
from harness.flow.flow_turn_advancement import FlowTurnAdvancing
from harness.run.active_run_locating import ActiveRunLocating

"""
solid-name: FlowStepper
solid-category: service
solid-spec: [SPEC-080]
solid-description: Advances a workflow by applying its submitted outputs to the active run.
"""


class FlowStepper(FlowStepping):
    def __init__(
        self,
        entry: FlowStepEntering,
        turns: FlowTurnAdvancing,
        locations: ActiveRunLocating,
        waiter: ParallelDelegationWaiting | None = None,
    ) -> None:
        self._entry = entry
        self._turns = turns
        self._locations = locations
        self._waiter = waiter

    def flow_next(
        self,
        outputs: dict | None = None,
        run_id: str | None = None,
        delegation_failures: list[SubagentLaunchFailure] | None = None,
    ) -> FlowNextResult:
        owner = self._locations.locate(run_id)
        result = self._entry.advance(
            owner,
            partial(
                self._turns.advance,
                outputs=outputs,
                delegation_failures=delegation_failures,
            ),
        )
        if self._waiter is None:
            return result
        resume = partial(self._turns.advance, outputs=None, delegation_failures=None)
        return self._waiter.finish(
            owner, result, lambda: self._entry.advance(owner, resume)
        )
