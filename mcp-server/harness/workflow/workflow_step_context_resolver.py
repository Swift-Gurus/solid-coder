"""Resolves the nested runtime context visible to one workflow step."""

from __future__ import annotations

from dataclasses import replace

from harness.include.included_workflow_instance import IncludedWorkflowInstance
from harness.workflow.resolved_workflow_context_value import (
    ResolvedWorkflowContextValue,
)
from harness.workflow.workflow_context_value import WorkflowContextValue
from harness.workflow.workflow_context_values import WorkflowContextValues
from harness.workflow.workflow_results_visibility_selecting import (
    WorkflowResultsVisibilitySelecting,
)
from harness.workflow.workflow_run_context import WorkflowRunContext
from harness.workflow.workflow_step_context_resolving import (
    WorkflowStepContextResolving,
)

"""
solid-name: WorkflowStepContextResolver
solid-category: service
solid-spec: [SPEC-030, SPEC-037]
solid-description: Resolves root or included-workflow parameters, completed outputs, and item visibility for one executable step.
"""


class WorkflowStepContextResolver(WorkflowStepContextResolving):
    def __init__(
        self,
        results_selector: WorkflowResultsVisibilitySelecting,
    ) -> None:
        self._results_selector = results_selector

    def resolve(
        self,
        context: WorkflowRunContext,
        workflow_instance: IncludedWorkflowInstance | None,
        item: object,
    ) -> WorkflowRunContext:
        if workflow_instance is None:
            return replace(
                self.resolve_item(context, item),
                workflows=self._results_selector.select(
                    context.workflows,
                    None,
                ),
            )

        local_completions = []
        local_skips = []
        for identity in workflow_instance.steps.entries:
            completed = context.completed_steps.find(identity.execution_step_id)
            if completed.present and completed.value is not None:
                local_completions.append(
                    WorkflowContextValue(
                        name=identity.local_step_id,
                        value=completed.value,
                    )
                )
            skipped = context.skipped_steps.find(identity.execution_step_id)
            if skipped.present and skipped.value is not None:
                local_skips.append(
                    WorkflowContextValue(
                        name=identity.local_step_id,
                        value=skipped.value,
                    )
                )
        return replace(
            self.resolve_item(context, item),
            parameters=workflow_instance.inputs,
            completed_steps=WorkflowContextValues(entries=local_completions),
            skipped_steps=WorkflowContextValues(entries=local_skips),
            workflows=self._results_selector.select(
                context.workflows,
                workflow_instance,
            ),
        )

    def resolve_item(
        self,
        context: WorkflowRunContext,
        item: object,
    ) -> WorkflowRunContext:
        return replace(
            context,
            item=ResolvedWorkflowContextValue(present=True, value=item),
        )
