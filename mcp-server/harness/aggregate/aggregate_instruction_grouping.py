"""Defines grouping of bound aggregate instructions."""

from typing import Protocol

from harness.aggregate.aggregate_assignment import AggregateAssignment
from harness.aggregate.aggregate_instruction_group import AggregateInstructionGroup

"""
solid-name: AggregateInstructionGrouping
solid-category: abstraction
solid-spec: [SPEC-045, SPEC-052, SPEC-068]
solid-description: Contract for grouping equivalent aggregate instructions with their original assignments.
"""


class AggregateInstructionGrouping(Protocol):
    def group(
        self, assignments: list[AggregateAssignment]
    ) -> list[AggregateInstructionGroup]: ...
