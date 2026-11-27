"""Groups equivalent instructions without losing candidate bindings."""

from harness.aggregate.aggregate_assignment import AggregateAssignment
from harness.aggregate.aggregate_instruction_group import AggregateInstructionGroup
from harness.aggregate.aggregate_instruction_group_creating import (
    AggregateInstructionGroupCreating,
)
from harness.aggregate.aggregate_instruction_grouping import (
    AggregateInstructionGrouping,
)
from harness.step.authored_instruction_matching import AuthoredInstructionMatching

"""
solid-name: AggregateInstructionGrouper
solid-category: service
solid-spec: [SPEC-045, SPEC-052, SPEC-068]
solid-description: Groups equivalent bound instructions in authored order while retaining their applicable assignments.
"""


class AggregateInstructionGrouper(AggregateInstructionGrouping):
    def __init__(
        self,
        matcher: AuthoredInstructionMatching,
        groups: AggregateInstructionGroupCreating,
    ) -> None:
        self._matcher = matcher
        self._groups = groups

    def group(
        self, assignments: list[AggregateAssignment]
    ) -> list[AggregateInstructionGroup]:
        groups: list[AggregateInstructionGroup] = []
        for assignment in assignments:
            for step in assignment.steps:
                matching = self._matcher.find([group.step for group in groups], step)
                if matching is None:
                    groups.append(self._groups.create(step, assignment))
                else:
                    groups[matching].assignments.append(assignment)
        return groups
