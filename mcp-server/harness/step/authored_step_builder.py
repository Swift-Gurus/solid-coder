from harness.expression.interpolator import TemplateRendering
from harness.step.authored_step_building import AuthoredStepBuilding
from harness.step.authored_step_coordinate import AuthoredStepCoordinate
from harness.step.step_combined_presentation_checking import (
    StepCombinedPresentationChecking,
)
from harness.step.step_def import StepDef
from harness.step.step_presentation_value import StepPresentationValue
from harness.template.template_value_rendering import TemplateValueRendering
from harness.workflow.workflow_run_context import WorkflowRunContext

"""
solid-name: AuthoredStepBuilder
solid-category: service
solid-spec: [SPEC-079]
solid-description: Resolves shared step instructions and context while preserving complete execution prompts.
"""


class AuthoredStepBuilder(AuthoredStepBuilding):
    def __init__(
        self,
        renderer: TemplateRendering,
        presentation: StepCombinedPresentationChecking,
        values: TemplateValueRendering | None = None,
    ) -> None:
        self._renderer = renderer
        self._values = values
        self._presentation = presentation

    def build(
        self, step: StepDef, context: WorkflowRunContext
    ) -> AuthoredStepCoordinate:
        prompt = self._renderer.render(step.authored_prompt or step.prompt, context)
        execution = self._renderer.render(step.prompt, context)
        inputs = None
        target = None
        shared = None
        included = step.workflow_instance
        combined = self._presentation.is_combined(step)
        if combined:
            shared = prompt
        if combined or step.presentation is not None:
            if included and included.for_each and included.for_each.label:
                target = self._renderer.render(
                    "{{" + included.for_each.label.value + "}}",
                    included.condition_context,
                )
            if self._values is not None:
                target = self._values.render(
                    StepPresentationValue("target", context, target or step.id)
                )
        if step.presentation is not None:
            inputs = self._renderer.render(step.presentation.context, context)
            if self._values is not None:
                projected = self._values.render(
                    StepPresentationValue("context", context, inputs)
                )
            else:
                projected = inputs
            suffix = f"\n\nTarget: {target or step.id}\n{inputs}"
            prompt += suffix
            execution += suffix
        return AuthoredStepCoordinate(
            workflow_id="",
            step_id=step.id,
            prompt=prompt,
            outputs=step.outputs,
            context=projected if inputs is not None else None,
            target=target,
            shared_prompt=shared,
            execution_prompt=execution,
        )
