"""Materializes engine-owned collection metric step instances."""

from __future__ import annotations

from harness.collection.collection_metric_evaluating import CollectionMetricEvaluating
from harness.iteration.for_each_items_resolving import ForEachItemsResolving
from harness.metric_assessment.source_metric_assessment_resolver import (
    MetricAssessmentResolving,
)
from harness.models import StepDef, StepInstance, StepOutputs
from harness.step.step_instance_building import StepInstanceBuilding
from harness.workflow.workflow_run_context import WorkflowRunContext
from harness.workflow.workflow_step_context_resolving import (
    WorkflowStepContextResolving,
)

"""
solid-name: CollectionMetricStepInstanceBuilder
solid-category: decorator
solid-spec: [SPEC-053, SPEC-054, SPEC-056]
solid-description: Completes collection-backed metric instances with deterministic values and preserved source assessments.
"""


class CollectionMetricStepInstanceBuilder(StepInstanceBuilding):
    def __init__(
        self,
        delegate: StepInstanceBuilding,
        items_resolver: ForEachItemsResolving,
        evaluator: CollectionMetricEvaluating,
        context_resolver: WorkflowStepContextResolving,
        assessment_resolver: MetricAssessmentResolving,
    ) -> None:
        self._delegate = delegate
        self._items_resolver = items_resolver
        self._evaluator = evaluator
        self._context_resolver = context_resolver
        self._assessment_resolver = assessment_resolver

    def build(
        self,
        step: StepDef,
        context: WorkflowRunContext,
        item: object,
        instance_id: str,
        iteration_index: int | None = None,
    ) -> StepInstance:
        calculation = step.metric_calculation
        if calculation is None:
            return self._delegate.build(
                step,
                context,
                item,
                instance_id,
                iteration_index,
            )
        scoped_context = self._context_resolver.resolve(
            context,
            step.workflow_instance,
            item,
        )
        entries = self._items_resolver.resolve(
            step.id,
            calculation.source,
            scoped_context,
        )
        evaluation = self._evaluator.evaluate(
            calculation,
            entries,
            scoped_context,
        )
        assessment = self._assessment_resolver.resolve(evaluation, scoped_context)
        return StepInstance(
            step_id=step.id,
            instance_id=instance_id,
            item=item,
            prompt="",
            iteration_index=iteration_index,
            automatic_outputs=StepOutputs(
                values={
                    "value": evaluation.value,
                    "additional_info": {
                        "reasoning": assessment.reasoning,
                        "evidence": assessment.evidence,
                    },
                }
            ),
            metric_calculation=evaluation,
            workflow_instance=step.workflow_instance,
            authored_prompt="",
        )
