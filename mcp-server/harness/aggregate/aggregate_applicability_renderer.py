"""Presents workflow applicability for aggregate items."""

from harness.aggregate.aggregate_assignment import AggregateAssignment
from harness.aggregate.aggregate_item_assignment import AggregateItemAssignment
from harness.aggregate.aggregate_prompt_rendering import AggregatePromptRendering

"""
solid-name: AggregateApplicabilityRenderer
solid-category: service
solid-spec: [SPEC-045, SPEC-052, SPEC-068]
solid-description: Renders the existing aggregate item-to-workflow applicability matrix.
"""


class AggregateApplicabilityRenderer(AggregatePromptRendering):
    def render(self, assignments: list[AggregateAssignment]) -> str:
        item_assignments: list[AggregateItemAssignment] = []
        for assignment in assignments:
            item = next(
                (
                    candidate
                    for candidate in item_assignments
                    if candidate.label == assignment.item_label
                ),
                None,
            )
            if item is None:
                item = AggregateItemAssignment(label=assignment.item_label)
                item_assignments.append(item)
            if assignment.workflow_alias not in item.workflow_aliases:
                item.workflow_aliases.append(assignment.workflow_alias)

        return "\n".join(
            f"{item.label}: {', '.join(item.workflow_aliases)}"
            for item in item_assignments
        )
