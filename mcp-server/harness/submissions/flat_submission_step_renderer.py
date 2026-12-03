from __future__ import annotations

from harness.aggregate.aggregate_prompt_rendering import AggregatePromptRendering
from harness.step.authored_step_reading import AuthoredStepReading
from harness.step.batch_step_rendering import BatchStepRendering
from harness.step.step_result import StepResult
from harness.submissions.flat_assignment_rendering import FlatAssignmentRendering
from harness.submissions.flat_instruction_section_rendering import (
    FlatInstructionSectionRendering,
)
from harness.submissions.flat_step_instruction_grouping import (
    FlatStepInstructionGrouping,
)
from harness.submissions.flat_submission_schema_rendering import (
    FlatSubmissionSchemaRendering,
)
from harness.template.template_value_rendering import TemplateValueRendering

"""
solid-name: FlatSubmissionStepRenderer
solid-category: service
solid-spec: [SPEC-079]
solid-description: Renders flat workflow instructions, pending tasks and their output contracts.
"""


class FlatSubmissionStepRenderer(BatchStepRendering):
    def __init__(
        self,
        grouping: FlatStepInstructionGrouping,
        sections: FlatInstructionSectionRendering,
        shared_sections: TemplateValueRendering[AuthoredStepReading],
        assignments: FlatAssignmentRendering,
        applicability: AggregatePromptRendering,
        schema: FlatSubmissionSchemaRendering,
    ) -> None:
        self._grouping = grouping
        self._sections = sections
        self._shared_sections = shared_sections
        self._assignments = assignments
        self._applicability = applicability
        self._schema = schema

    def render(self, steps: list[StepResult]) -> str:
        shared = bool(steps) and all(
            step.authored_step is not None
            and step.authored_step.shared_prompt is not None
            for step in steps
        )
        groups = self._grouping.group(steps)
        if shared and len(
            {(group.step.workflow_id, group.step.step_id) for group in groups}
        ) != len(groups):
            shared = False
        sections = []
        workflows: dict[str, list[str]] = {}
        indexes = {}
        assignments = []
        for number, group in enumerate(groups, start=1):
            section = (
                f"Step: {group.step.step_id}\n{self._shared_sections.render(group.step)}"
                if shared
                else self._sections.render(group.step, number)
            )
            sections.append(section)
            workflows.setdefault(group.step.workflow_id, []).append(section)
            for assignment in group.assignments:
                indexes[assignment.instance_id] = number
                assignments.append(assignment)
        rows = "\n".join(
            self._assignments.render(step, indexes[step.instance_id], shared=shared)
            for step in steps
        )
        guidance = (
            "Each result must match its instruction's result schema. Use each ID at most once. "
            "Accepted assignments are already saved; do not resend them. "
            "For a rejected or omitted assignment, send its complete result, not a field-level patch. "
            "You may submit a subset. The workflow advances after all results in the current batch are accepted."
        )
        if shared:
            workflow_text = "\n\n".join(
                f"Workflow: {name}\n\n" + "\n\n".join(parts)
                for name, parts in workflows.items()
            )
            return (
                "Follow the workflow instructions for the listed assignments.\n\n"
                + workflow_text
                + "\n\nAssignments:\n"
                + self._applicability.render(assignments)
                + "\n\nReview checklist:\n"
                + rows
                + "\n\nCall flow_next with outputs matching this schema. "
                + guidance
                + "\n"
                + self._schema.render(steps)
            )
        return (
            "Follow the authored instructions for every pending assignment below.\n\n"
            + "\n\n".join(sections)
            + "\n\nPending assignments:\n"
            + rows
            + '\n\nCall flow_next with outputs: {"submissions": [{"id": "<assignment ID>", "result": {"<named output>": "<value>"}}]}. '
            + guidance
        )
