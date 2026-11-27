from typing import Protocol

from harness.step.step_result import StepResult

"""
solid-name: FlatAssignmentRendering
solid-category: abstraction
solid-spec: [SPEC-068]
solid-description: Contract for rendering a persisted flat submission address and its instruction reference.
"""


class FlatAssignmentRendering(Protocol):
    def render(
        self, step: StepResult, instruction_number: int, shared: bool = False
    ) -> str: ...
