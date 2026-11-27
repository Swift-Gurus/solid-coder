"""Constructs aggregate instruction group records."""

from harness.aggregate.aggregate_assignment import AggregateAssignment
from harness.aggregate.aggregate_instruction_group import AggregateInstructionGroup
from harness.aggregate.aggregate_instruction_group_creating import (
    AggregateInstructionGroupCreating,
)
from harness.step.authored_step_reading import AuthoredStepReading

"""
solid-name: AggregateInstructionGroupFactory
solid-category: service
solid-description: Constructs bound instruction group records for aggregate presentation.
"""


class AggregateInstructionGroupFactory(AggregateInstructionGroupCreating):
    def create(
        self, step: AuthoredStepReading, assignment: AggregateAssignment
    ) -> AggregateInstructionGroup:
        return AggregateInstructionGroup(step=step, assignments=[assignment])
