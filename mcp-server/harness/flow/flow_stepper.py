from functools import partial

from harness.delegation.subagent.subagent_launch_failure import SubagentLaunchFailure
from harness.flow.flow_next_result import FlowNextResult
from harness.flow.flow_step_entry import FlowStepEntering
from harness.flow.flow_stepping import FlowStepping
from harness.flow.flow_turn_advancement import FlowTurnAdvancing

"""
solid-name: FlowStepper
solid-category: service
solid-spec: [SPEC-080]
solid-description: Advances a workflow by applying its submitted outputs to the active run.
"""


class FlowStepper(FlowStepping):
    def __init__(self, entry: FlowStepEntering, turns: FlowTurnAdvancing) -> None:
        self._entry = entry
        self._turns = turns

    def flow_next(
        self,
        outputs: dict | None = None,
        run_id: str | None = None,
        delegation_failures: list[SubagentLaunchFailure] | None = None,
    ) -> FlowNextResult:
        return self._entry.advance(
            run_id,
            partial(
                self._turns.advance,
                outputs=outputs,
                delegation_failures=delegation_failures,
            ),
        )
