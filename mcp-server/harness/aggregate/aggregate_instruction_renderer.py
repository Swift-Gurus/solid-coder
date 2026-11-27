from harness.aggregate.aggregate_instruction_group import AggregateInstructionGroup
from harness.aggregate.aggregate_instruction_rendering import (
    AggregateInstructionRendering,
)

"""
solid-name: AggregateInstructionRenderer
solid-category: service
solid-spec: [SPEC-045, SPEC-052, SPEC-068]
solid-description: Renders bound aggregate instructions and their applicable submission coordinates.
"""


class AggregateInstructionRenderer(AggregateInstructionRendering):
    def render(self, group: AggregateInstructionGroup) -> str:
        step = group.step
        targets = "\n".join(
            f"Item: {assignment.item_label}\nWorkflow alias: {assignment.workflow_alias}\nStep: {step.step_id}"
            for assignment in group.assignments
        )
        return (
            f"Workflow: {step.workflow_id}\nStep: {step.step_id}\n{step.prompt}\n"
            f"Applicable assignments:\n{targets}"
        )
