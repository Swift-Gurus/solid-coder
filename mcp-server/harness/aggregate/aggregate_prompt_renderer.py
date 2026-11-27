"""Coordinates aggregate instruction and applicability presentation."""

from harness.aggregate.aggregate_assignment import AggregateAssignment
from harness.aggregate.aggregate_instruction_grouping import (
    AggregateInstructionGrouping,
)
from harness.aggregate.aggregate_instruction_rendering import (
    AggregateInstructionRendering,
)
from harness.aggregate.aggregate_prompt_rendering import AggregatePromptRendering

"""
solid-name: AggregatePromptRenderer
solid-category: service
solid-spec: [SPEC-045, SPEC-052, SPEC-068]
solid-description: Coordinates bound instruction sections and aggregate item applicability presentation.
"""


class AggregatePromptRenderer(AggregatePromptRendering):
    def __init__(
        self,
        grouping: AggregateInstructionGrouping,
        instructions: AggregateInstructionRendering,
        applicability: AggregatePromptRendering,
    ) -> None:
        self._grouping = grouping
        self._instructions = instructions
        self._applicability = applicability

    def render(self, assignments: list[AggregateAssignment]) -> str:
        instruction_text = "\n\n".join(
            self._instructions.render(group)
            for group in self._grouping.group(assignments)
        )
        return (
            "Follow each authored step below in order.\n\n"
            f"{instruction_text}\n\nAssignments:\n{self._applicability.render(assignments)}"
        )
