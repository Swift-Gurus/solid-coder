from typing import Protocol

from harness.flow.flow_def import FlowDef
from harness.step.step_instance import StepInstance

"""
solid-name: AggregateStepPresentationBuilding
solid-category: abstraction
solid-spec: [SPEC-079]
solid-description: Contract for constructing aggregate step presentation.
"""


class AggregateStepPresentationBuilding(Protocol):
    def build(
        self, flow: FlowDef, boundary_id: str, seed: StepInstance
    ) -> StepInstance: ...
