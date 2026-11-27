"""Defines construction of addressed aggregate instruction groups."""

from typing import Protocol

from harness.aggregate.aggregate_assignment import AggregateAssignment
from harness.aggregate.aggregate_instruction_group import AggregateInstructionGroup
from harness.step.authored_step_reading import AuthoredStepReading

"""
solid-name: AggregateInstructionGroupCreating
solid-category: abstraction
solid-description: Contract for constructing aggregate instruction groups from original assignments.
"""


class AggregateInstructionGroupCreating(Protocol):
    def create(
        self, step: AuthoredStepReading, assignment: AggregateAssignment
    ) -> AggregateInstructionGroup: ...
