"""Coordinates resolution of published workflow-output values."""

from __future__ import annotations

from collections.abc import Callable
from typing import Protocol

from harness.include.included_workflow_instance import IncludedWorkflowInstance
from harness.workflow.workflow_output_declaration import WorkflowOutputDeclaration
from harness.workflow.workflow_output_value_resolving import (
    WorkflowOutputValueResolving,
)
from harness.workflow.workflow_output_values import WorkflowOutputValues
from harness.workflow.workflow_output_values_resolving import (
    WorkflowOutputValuesResolving,
)
from harness.workflow.workflow_run_context import WorkflowRunContext

"""
solid-name: RootWorkflowOutputValuesResolving
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for resolving validated outputs of an independent completed workflow.
"""


class RootWorkflowOutputValuesResolving(Protocol):
    def resolve_root(
        self,
        scope: str,
        outputs: list[WorkflowOutputDeclaration],
        context: WorkflowRunContext,
    ) -> WorkflowOutputValues: ...


"""
solid-name: WorkflowOutputValuesResolver
solid-category: service
solid-spec: [SPEC-037]
solid-description: Coordinates resolution of the declared outputs published by one workflow instance.
"""


class WorkflowOutputValuesResolver(
    WorkflowOutputValuesResolving, RootWorkflowOutputValuesResolving
):
    def __init__(self, value_resolver: WorkflowOutputValueResolving) -> None:
        self._value_resolver = value_resolver

    def resolve(
        self,
        instance: IncludedWorkflowInstance,
        outputs: list[WorkflowOutputDeclaration],
        context: WorkflowRunContext,
    ) -> WorkflowOutputValues:
        return self._resolve(
            instance.instance_id,
            outputs,
            context,
            lambda step_id: instance.steps.require_local(step_id).execution_step_id,
        )

    def resolve_root(
        self,
        scope: str,
        outputs: list[WorkflowOutputDeclaration],
        context: WorkflowRunContext,
    ) -> WorkflowOutputValues:
        return self._resolve(scope, outputs, context, lambda step_id: step_id)

    def _resolve(
        self,
        scope: str,
        outputs: list[WorkflowOutputDeclaration],
        context: WorkflowRunContext,
        identity: Callable[[str], str],
    ) -> WorkflowOutputValues:
        return WorkflowOutputValues(
            entries=[
                self._value_resolver.resolve(
                    scope, identity(output.reference.step_id), output, context
                )
                for output in outputs
            ]
        )
