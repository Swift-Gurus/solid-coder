from harness.aggregate.aggregate_assignment import AggregateAssignment
from harness.aggregate.aggregate_instruction_group import AggregateInstructionGroup
from harness.aggregate.aggregate_instruction_grouping import (
    AggregateInstructionGrouping,
)
from harness.step.step_result import StepResult
from harness.submissions.flat_step_instruction_grouping import (
    FlatStepInstructionGrouping,
)

"""
solid-name: FlatStepInstructionGrouper
solid-category: service
solid-spec: [SPEC-079]
solid-description: Converts flat task-step submissions into labeled aggregate instruction groups for presentation.
"""


class FlatStepInstructionGrouper(FlatStepInstructionGrouping):
    def __init__(
        self, bound: AggregateInstructionGrouping, shared: AggregateInstructionGrouping
    ) -> None:
        self._bound = bound
        self._shared = shared

    def group(
        self, steps: list[StepResult], shared: bool
    ) -> list[AggregateInstructionGroup]:
        assignments = []
        for step in steps:
            authored = step.authored_step
            if authored is None or step.submission_id is None:
                raise ValueError(
                    "Flat presentation requires authored work and a submission ID"
                )
            target = authored.target or (
                step.batch.label if step.batch is not None else step.instance_id
            )
            assignments.append(
                AggregateAssignment(
                    item_label=target,
                    workflow_alias=authored.workflow_id,
                    instance_id=step.instance_id,
                    steps=[authored],
                )
            )
        return (self._shared if shared else self._bound).group(assignments)
