from harness.step.step_combined_presentation_checking import (
    StepCombinedPresentationChecking,
)
from harness.step.step_def import StepDef
from harness.workflow.workflow_presentation_mode import WorkflowPresentationMode

"""
solid-name: StepCombinedPresentationChecker
solid-category: service
solid-spec: [SPEC-079]
solid-description: Checks the effective presentation inherited by an included step.
"""


class StepCombinedPresentationChecker(StepCombinedPresentationChecking):
    def is_combined(self, step: StepDef) -> bool:
        return (
            step.workflow_instance is not None
            and step.workflow_instance.presentation is WorkflowPresentationMode.COMBINED
        )
