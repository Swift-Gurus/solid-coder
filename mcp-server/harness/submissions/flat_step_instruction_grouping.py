from typing import Protocol

from harness.aggregate.aggregate_instruction_group import AggregateInstructionGroup
from harness.step.step_result import StepResult

"""
solid-name: FlatStepInstructionGrouping
solid-category: abstraction
solid-spec: [SPEC-079]
solid-description: Contract for grouping flat task instructions with their existing step instances.
"""


class FlatStepInstructionGrouping(Protocol):
    def group(
        self, steps: list[StepResult], shared: bool
    ) -> list[AggregateInstructionGroup]: ...
