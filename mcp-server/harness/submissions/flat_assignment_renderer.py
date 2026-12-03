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
        target = step.batch.label if step.batch is not None else step.instance_id
        context = None
        if authored is not None and authored.shared_prompt is not None:
            target = authored.target or target
            context = authored.context
        if shared and authored is not None:
            assignment = (
                f"- [ ] {step.submission_id} · {target} · "
                f"{authored.workflow_id}/{authored.step_id}"
            )
        else:
            assignment = f"{step.submission_id}: target {target}; instruction {instruction_number}"
        lines = [assignment]
        lines.extend(f"  {line}" for line in (context or "").splitlines())
        if step.rejection_reason is not None:
            indent = "  " if shared or context else ""
            lines.append(f"{indent}Rejected: {step.rejection_reason}")
        return "\n".join(lines)
