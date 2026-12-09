"""Resolves canned completed step outputs for rule tests."""

from harness.run.run_state import RunState
from harness.step.step_outputs import StepOutputs

"""
solid-name: FakeCompletedStepOutputsResolver
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Returns predefined outputs for completed workflow steps so rule collaborators can be tested without running a flow.
"""


class FakeCompletedStepOutputsResolver:
    def __init__(self, outputs: dict[str, dict]) -> None:
        self._outputs = outputs

    def resolve(self, step_id: str, run_state: RunState) -> StepOutputs:
        return StepOutputs(self._outputs[step_id])
