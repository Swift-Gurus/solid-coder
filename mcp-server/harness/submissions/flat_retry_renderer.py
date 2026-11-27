from harness.flow.flow_next_result import FlowNextResult
from harness.step.ready_step_selecting import ReadyStepSelecting
from harness.step.sibling_batch_step_selecting import SiblingBatchStepSelecting
from harness.step.step_rendering import StepRendering
from harness.template.template_value_rendering import TemplateValueRendering

"""
solid-name: FlatRetryRenderer
solid-category: service
solid-spec: [SPEC-079]
solid-description: Presents pending flat corrections and instructions for newly eligible work.
"""


class FlatRetryRenderer(TemplateValueRendering[FlowNextResult]):
    def __init__(
        self,
        steps: StepRendering,
        ready: ReadyStepSelecting,
        siblings: SiblingBatchStepSelecting,
    ) -> None:
        self._steps = steps
        self._ready = ready
        self._siblings = siblings

    def render(self, value: FlowNextResult) -> str:
        selected = self._ready.select(value.steps)
        if selected is None:
            return self._steps.render_steps(value.steps)
        eligible = self._siblings.select(selected, value.steps)
        previous = value.previous_submission_ids or ()
        pending = [step for step in eligible if step.submission_id in previous]
        fresh = [step for step in eligible if step.submission_id not in previous]
        if not pending:
            return self._steps.render_steps(fresh)
        lines = [
            "Accepted assignments are already saved. Submit each pending ID's complete result using the instructions already supplied."
        ]
        for step in pending:
            reason = (
                f"Rejected: {step.rejection_reason}"
                if step.rejection_reason
                else "Result missing."
            )
            lines.append(f"- {step.submission_id}: {reason}")
        if fresh:
            lines.append(self._steps.render_steps(fresh))
        return "\n".join(lines)
