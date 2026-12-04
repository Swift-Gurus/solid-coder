"""Plans delegated invocations for one dependency-ready include boundary."""

from typing import Protocol

from harness.condition.condition_decision_evaluating import ConditionDecisionEvaluating
from harness.delegation.workflow_delegation_target import WorkflowDelegationTarget
from harness.delegation.workflow_invocation import WorkflowInvocation
from harness.include.include_alias_group import IncludeAliasGroup
from harness.include.included_workflow_invocation_context_builder import (
    IncludedWorkflowInvocationContextBuilding,
)
from harness.workflow.workflow_run_context import WorkflowRunContext

"""
solid-name: WorkflowInvocationPlanning
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for selecting and binding the eligible invocations of a delegated include.
"""


class WorkflowInvocationPlanning(Protocol):
    def plan(
        self,
        target: WorkflowDelegationTarget,
        group: IncludeAliasGroup,
        items: list[object],
        context: WorkflowRunContext,
    ) -> list[WorkflowInvocation]: ...


"""
solid-name: WorkflowInvocationPlanner
solid-category: service
solid-spec: [SPEC-080]
solid-description: Plans one independent invocation for each eligible source item with bound workflow inputs.
"""


class WorkflowInvocationPlanner(WorkflowInvocationPlanning):
    def __init__(
        self,
        invocation_context: IncludedWorkflowInvocationContextBuilding,
        conditions: ConditionDecisionEvaluating,
    ) -> None:
        self._invocation_context = invocation_context
        self._conditions = conditions

    def plan(
        self,
        target: WorkflowDelegationTarget,
        group: IncludeAliasGroup,
        items: list[object],
        context: WorkflowRunContext,
    ) -> list[WorkflowInvocation]:
        invocations = []
        for source_order, item in enumerate(items):
            item_context = self._invocation_context.scope(context, item)
            if (
                group.condition is not None
                and not self._conditions.evaluate(group.condition, item_context).matched
            ):
                continue
            prepared = self._invocation_context.build(group, source_order, item_context)
            invocations.append(
                WorkflowInvocation(
                    target=target,
                    include_coordinate=group.alias,
                    instance_id=prepared.instance_id,
                    source_order=source_order,
                    params={
                        binding.name: binding.value
                        for binding in prepared.inputs.entries
                    },
                    item=item,
                    publication_scope=group.runtime_owner_instance_id,
                )
            )
        return invocations
