from typing import Protocol

from harness.step.authored_step_coordinate import AuthoredStepCoordinate
from harness.step.step_def import StepDef
from harness.workflow.workflow_run_context import WorkflowRunContext

"""
solid-name: AuthoredStepBuilding
solid-category: abstraction
solid-spec: [SPEC-079]
solid-description: Resolves the authored instructions and model-visible inputs of a step.
"""


class AuthoredStepBuilding(Protocol):
    def build(
        self, step: StepDef, context: WorkflowRunContext
    ) -> AuthoredStepCoordinate: ...
