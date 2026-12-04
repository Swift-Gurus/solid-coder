"""Materializes one item-scoped included workflow DAG."""

from __future__ import annotations

from dataclasses import replace

from harness.condition.condition_decision_evaluating import ConditionDecisionEvaluating
from harness.include.include_alias_group import IncludeAliasGroup
from harness.include.included_workflow_dependencies_resolving import (
    IncludedWorkflowDependenciesResolving,
)
from harness.include.included_workflow_instance import IncludedWorkflowInstance
from harness.include.included_workflow_invocation_context_builder import (
    IncludedWorkflowInvocationContextBuilding,
)
from harness.include.included_workflow_step_identities import (
    IncludedWorkflowStepIdentities,
)
from harness.include.included_workflow_step_identity_resolving import (
    IncludedWorkflowStepIdentityResolving,
)
from harness.include.included_workflow_steps_resolving import (
    IncludedWorkflowStepsResolving,
)
from harness.metric.included_metric_calculation_resolving import (
    IncludedMetricCalculationResolving,
)
from harness.models import StepDef
from harness.step.step_reference_expression_mapper import StepReferenceExpressionMapping
from harness.workflow.workflow_run_context import WorkflowRunContext

"""
solid-name: IncludedWorkflowStepsResolver
solid-category: service
solid-spec: [SPEC-037]
solid-description: Materializes qualified child workflow steps for one mapped source item.
"""


class IncludedWorkflowStepsResolver(IncludedWorkflowStepsResolving):
    def __init__(
        self,
        invocation_context: IncludedWorkflowInvocationContextBuilding,
        identity_resolver: IncludedWorkflowStepIdentityResolving,
        dependency_resolver: IncludedWorkflowDependenciesResolving,
        metric_calculation_resolver: IncludedMetricCalculationResolving,
        condition_references: StepReferenceExpressionMapping,
    ) -> None:
        self._invocation_context = invocation_context
        self._identity_resolver = identity_resolver
        self._dependency_resolver = dependency_resolver
        self._metric_calculation_resolver = metric_calculation_resolver
        self._condition_references = condition_references

    def resolve(
        self,
        group: IncludeAliasGroup,
        templates: list[StepDef],
        iteration_index: int,
        item: object,
        context: WorkflowRunContext,
    ) -> list[StepDef]:
        workflow_instance = self._resolve_instance(
            group,
            templates,
            iteration_index,
            item,
            self._invocation_context.scope(context, item),
        )
        step_identities = workflow_instance.steps
        condition_identities = {
            entry.declaration_id: entry.local_step_id
            for entry in step_identities.entries
        }
        return [
            replace(
                template,
                id=step_identities.require_declaration(template.id).execution_step_id,
                depends_on=self._dependency_resolver.resolve(
                    template,
                    group,
                    step_identities,
                ),
                metric_calculation=self._metric_calculation_resolver.resolve(
                    template.metric_calculation,
                    step_identities,
                ),
                condition=(
                    template.condition.map_references(
                        self._condition_references, condition_identities
                    )
                    if template.condition is not None
                    else None
                ),
                workflow_instance=workflow_instance,
            )
            for template in templates
        ]

    def resolve_owner(
        self,
        group: IncludeAliasGroup,
        iteration_index: int,
        item: object,
        context: WorkflowRunContext,
        conditions: ConditionDecisionEvaluating,
    ) -> IncludedWorkflowInstance | None:
        item_context = self._invocation_context.scope(context, item)
        if (
            group.condition is not None
            and not conditions.evaluate(group.condition, item_context).matched
        ):
            return None
        return self._resolve_instance(group, [], iteration_index, item, item_context)

    def _resolve_instance(
        self,
        group: IncludeAliasGroup,
        templates: list[StepDef],
        iteration_index: int,
        item: object,
        item_context: WorkflowRunContext,
    ) -> IncludedWorkflowInstance:
        invocation = self._invocation_context.build(
            group, iteration_index, item_context
        )
        return IncludedWorkflowInstance(
            alias=group.alias,
            instance_id=invocation.instance_id,
            source_index=iteration_index,
            source_item=item,
            owner_instance_id=group.runtime_owner_instance_id,
            condition=group.condition,
            condition_context=invocation.item_context,
            inputs=invocation.inputs,
            steps=IncludedWorkflowStepIdentities(
                entries=[
                    self._identity_resolver.resolve(
                        template.id, group.alias, invocation.instance_id
                    )
                    for template in templates
                ]
            ),
            rule_workflow=group.rule_workflow,
            for_each=group.for_each,
            execution=group.execution,
            presentation=group.presentation,
            combined_presentation=group.combined_presentation,
        )
