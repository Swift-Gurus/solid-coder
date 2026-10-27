"""Prefers classification-record assessments over source-level summaries."""

from findings.metric_additional_info import MetricAdditionalInfo
from harness.collection.collection_metric_calculation import CollectionMetricCalculation
from harness.expression.expression_evaluating import ExpressionEvaluating
from harness.interpolation.interpolation_error import InterpolationError
from harness.metric_assessment.source_metric_assessment_resolver import (
    MetricAssessmentResolving,
)
from harness.serialization.structured_model_decoding import StructuredModelDecoding
from harness.workflow.workflow_run_context import WorkflowRunContext

"""
solid-name: ClassificationMetricAssessmentResolver
solid-category: decorator
solid-description: Resolves metric assessments from relevant classification evidence, with source-summary fallback for empty or unaudited collections.
"""


class ClassificationMetricAssessmentResolver(MetricAssessmentResolving):
    def __init__(
        self,
        expressions: ExpressionEvaluating,
        decoder: StructuredModelDecoding[list[MetricAdditionalInfo | None]],
        fallback: MetricAssessmentResolving,
    ) -> None:
        self._expressions = expressions
        self._decoder = decoder
        self._fallback = fallback

    def resolve(
        self, calculation: CollectionMetricCalculation, context: WorkflowRunContext
    ) -> MetricAdditionalInfo:
        try:
            entries = self._expressions.evaluate(
                calculation.source.expression.value, context
            )
        except InterpolationError:
            return self._fallback.resolve(calculation, context)
        records = self._decoder.decode(entries, "classification record assessments")
        indexes = calculation.matched_indexes or range(len(records))
        assessments = [
            assessment
            for index in indexes
            if (assessment := records[index]) is not None
        ]
        if not assessments:
            return self._fallback.resolve(calculation, context)
        return MetricAdditionalInfo(
            reasoning="\n".join(assessment.reasoning for assessment in assessments),
            evidence="\n".join(assessment.evidence for assessment in assessments),
        )
