"""Resolves authored include policy against its enclosing runtime policy."""

from collections.abc import Callable
from dataclasses import replace
from typing import Protocol

from harness.delegation.worker_mode import WorkerMode
from harness.include.workflow_include_runtime import WorkflowIncludeRuntime
from harness.workflow.workflow_execution_mode import WorkflowExecutionMode

"""
solid-name: WorkflowIncludePolicyResolving
solid-category: abstraction
solid-spec: [SPEC-067]
solid-description: Contract for resolving omitted execution and presentation settings from enclosing workflow policy.
"""


class WorkflowIncludePolicyResolving(Protocol):
    def resolve(
        self, child: WorkflowIncludeRuntime, parent: WorkflowIncludeRuntime
    ) -> WorkflowIncludeRuntime: ...


"""
solid-name: WorkflowIncludePolicyResolver
solid-category: service
solid-spec: [SPEC-067]
solid-description: Resolves effective workflow execution and presentation modes while preserving explicit local overrides.
"""


class WorkflowIncludePolicyResolver:
    def __init__(self, parallel_delegate: Callable[[], WorkerMode]) -> None:
        self._parallel_delegate = parallel_delegate

    def resolve(
        self, child: WorkflowIncludeRuntime, parent: WorkflowIncludeRuntime
    ) -> WorkflowIncludeRuntime:
        execution = (
            child.execution
            if child.execution_declared
            and parent.execution is not WorkflowExecutionMode.PARALLEL
            else parent.execution
        )
        return replace(
            child,
            execution=execution,
            delegate=child.delegate
            or (
                (parent.delegate or self._parallel_delegate())
                if execution is WorkflowExecutionMode.PARALLEL
                else None
            ),
            presentation=child.presentation
            if child.presentation_declared
            else parent.presentation,
        )
