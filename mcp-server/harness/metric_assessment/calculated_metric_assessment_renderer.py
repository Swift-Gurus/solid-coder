"""Identifies metric sources that did not provide an authored assessment."""

from findings.metric_additional_info import MetricAdditionalInfo
from harness.collection.collection_metric_calculation import CollectionMetricCalculation
from harness.workflow.workflow_run_context import WorkflowRunContext

"""
solid-name: CalculatedMetricAssessmentRenderer
solid-category: service
solid-description: Supplies fallback assessments for calculated metrics that lack an authored evaluation.
"""


class CalculatedMetricAssessmentRenderer:
    def resolve(
        self, calculation: CollectionMetricCalculation, context: WorkflowRunContext
    ) -> MetricAdditionalInfo:
        return MetricAdditionalInfo(
            reasoning="No model assessment was supplied; the measurement uses the authored metric conditions.",
            evidence=f"Source collection: {calculation.source.expression.value}. Computation is recorded in derivation.",
        )
