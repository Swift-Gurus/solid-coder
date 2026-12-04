"""Resolves invocation identity and typed include inputs before step expansion."""

from dataclasses import replace
from typing import Protocol

from harness.include.include_alias_group import IncludeAliasGroup
from harness.include.included_workflow_invocation_context import (
    IncludedWorkflowInvocationContext,
)
from harness.workflow.resolved_workflow_context_value import (
    ResolvedWorkflowContextValue,
)
from harness.workflow.workflow_input_bindings_resolving import (
    WorkflowInputBindingsResolving,
)
from harness.workflow.workflow_run_context import WorkflowRunContext

"""
solid-name: IncludedWorkflowInvocationContextBuilding
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for preparing an included workflow's typed context and source identity.
"""


class IncludedWorkflowInvocationContextBuilding(Protocol):
    def scope(
        self, context: WorkflowRunContext, item: object
    ) -> WorkflowRunContext: ...

    def build(
        self,
        group: IncludeAliasGroup,
        source_index: int,
        item_context: WorkflowRunContext,
    ) -> IncludedWorkflowInvocationContext: ...


"""
solid-name: IncludedWorkflowInvocationContextBuilder
solid-category: service
solid-spec: [SPEC-080]
solid-description: Resolves typed include inputs and instance identity against the item and parent context.
"""


class IncludedWorkflowInvocationContextBuilder(
    IncludedWorkflowInvocationContextBuilding
):
    def __init__(self, input_resolver: WorkflowInputBindingsResolving) -> None:
        self._input_resolver = input_resolver

    def scope(self, context: WorkflowRunContext, item: object) -> WorkflowRunContext:
        return replace(
            context,
            item=ResolvedWorkflowContextValue(present=True, value=item),
        )

    def build(
        self,
        group: IncludeAliasGroup,
        source_index: int,
        item_context: WorkflowRunContext,
    ) -> IncludedWorkflowInvocationContext:
        return IncludedWorkflowInvocationContext(
            instance_id=f"{group.alias}-{source_index + 1}",
            item_context=item_context,
            inputs=self._input_resolver.resolve(group.input_bindings, item_context),
        )
