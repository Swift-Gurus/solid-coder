from dataclasses import dataclass
from typing import Literal

from harness.workflow.workflow_run_context import WorkflowRunContext

"""
solid-name: StepPresentationValue
solid-category: model
solid-spec: [SPEC-079]
solid-description: Carries scoped task inputs and a fallback value for presentation.
"""


@dataclass(frozen=True)
class StepPresentationValue:
    kind: Literal["target", "context"]
    context: WorkflowRunContext
    fallback: str

    def __str__(self) -> str:
        return self.fallback
