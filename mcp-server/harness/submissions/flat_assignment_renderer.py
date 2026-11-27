from harness.step.step_result import StepResult
from harness.submissions.flat_assignment_rendering import FlatAssignmentRendering

"""
solid-name: FlatAssignmentRenderer
solid-category: utility
solid-spec: [SPEC-068]
solid-description: Formats flat submission addresses and pending task checklists.
"""


class FlatAssignmentRenderer(FlatAssignmentRendering):
    def render(
        self, step: StepResult, instruction_number: int, shared: bool = False
    ) -> str:
        authored = step.authored_step
        if shared and authored is not None and authored.context is not None:
            target = authored.target or (
                step.batch.label if step.batch is not None else step.instance_id
            )
            lines = [
                (
                    f"- [ ] {step.submission_id} · {target} · "
                    f"{authored.workflow_id}/{authored.step_id}"
                )
            ]
            lines.extend(f"  {line}" for line in authored.context.splitlines())
            if step.rejection_reason is not None:
                lines.append(f"  Rejected: {step.rejection_reason}")
            return "\n".join(lines)
        target = step.batch.label if step.batch is not None else step.instance_id
        assignment = (
            f"{step.submission_id}: target {target}; instruction {instruction_number}"
        )
        if step.rejection_reason is not None:
            assignment += f"\nRejected: {step.rejection_reason}"
        return assignment
