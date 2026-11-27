from typing import Protocol

from harness.step.step_result import StepResult

"""
solid-name: FlatSubmissionSchemaRendering
solid-category: abstraction
solid-spec: [SPEC-079]
solid-description: Contract for presenting the output schemas of a flat submission batch.
"""


class FlatSubmissionSchemaRendering(Protocol):
    def render(self, steps: list[StepResult]) -> str: ...
