from harness.flow.flat_retry_flow_next_result import FlatRetryFlowNextResult
from harness.step.batch_step_rendering import BatchStepRendering
from harness.template.template_value_rendering import TemplateValueRendering

"""
solid-name: FlatRetryRenderer
solid-category: service
solid-spec: [SPEC-079]
solid-description: Presents omitted or rejected results from the current flat submission batch.
"""


class FlatRetryRenderer(TemplateValueRendering[FlatRetryFlowNextResult]):
    def __init__(self, instructions: BatchStepRendering) -> None:
        self._instructions = instructions

    def render(self, value: FlatRetryFlowNextResult) -> str:
        notice = (
            "The current batch is incomplete. The IDs below are from the instructions already supplied. "
            "Submit each ID's complete result to finish this batch. Accepted results are already saved."
        )
        if value.include_instructions:
            return f"{notice}\n\n{self._instructions.render(value.steps)}"
        lines = [notice]
        for step in value.steps:
            reason = (
                f"Rejected: {step.rejection_reason}"
                if step.rejection_reason
                else "Result missing."
            )
            lines.append(f"- {step.submission_id}: {reason}")
        return "\n".join(lines)
