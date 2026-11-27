"""Associates one bound instruction with its applicable assignments."""

from dataclasses import dataclass, field

from harness.aggregate.aggregate_assignment import AggregateAssignment
from harness.step.authored_step_reading import AuthoredStepReading

"""
solid-name: AggregateInstructionGroup
solid-category: model
solid-spec: [SPEC-045, SPEC-052, SPEC-068]
solid-description: Associates a bound instruction with the original aggregate assignments that use it.
"""


@dataclass(frozen=True)
class AggregateInstructionGroup:
    step: AuthoredStepReading
    assignments: list[AggregateAssignment] = field(default_factory=list)
