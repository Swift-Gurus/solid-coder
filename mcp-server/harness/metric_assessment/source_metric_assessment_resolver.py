"""Resolves model assessments independently of metric arithmetic."""

from typing import Protocol

from findings.metric_additional_info import MetricAdditionalInfo
from harness.collection.collection_metric_calculation import CollectionMetricCalculation
from harness.expression.expression_evaluating import ExpressionEvaluating
from harness.interpolation.interpolation_error import InterpolationError
from harness.serialization.structured_model_decoding import StructuredModelDecoding
from harness.workflow.workflow_run_context import WorkflowRunContext

"""
solid-name: MetricAssessmentResolving
solid-category: abstraction
solid-description: Contract for obtaining reasoning and source evidence supporting a collection-derived measurement in its workflow scope.
"""


class MetricAssessmentResolving(Protocol):
    def resolve(
        self, calculation: CollectionMetricCalculation, context: WorkflowRunContext
    ) -> MetricAdditionalInfo: ...


"""
solid-name: SourceMetricAssessmentResolver
solid-category: service
solid-description: Preserves authored source assessments for populated or empty classifications and projected workflow results, with explicit fallback for sources without assessments.
"""


class SourceMetricAssessmentResolver:
    def __init__(
        self,
        expressions: ExpressionEvaluating,
        decoder: StructuredModelDecoding[list[MetricAdditionalInfo]],
        fallback: MetricAssessmentResolving,
    ) -> None:
        self._expressions = expressions
        self._decoder = decoder
        self._fallback = fallback

    def resolve(
        self, calculation: CollectionMetricCalculation, context: WorkflowRunContext
    ) -> MetricAdditionalInfo:
        owner = calculation.source.expression.value.rsplit(".outputs.", 1)[0]
        try:
            value = self._expressions.evaluate(
                f"{owner}.outputs.additional_info", context
            )
        except InterpolationError:
            return self._fallback.resolve(calculation, context)
        values = value if isinstance(value, list) else [value]
        assessments = self._decoder.decode(values, "source metric assessments")
        if not assessments:
            return self._fallback.resolve(calculation, context)
        return MetricAdditionalInfo(
            reasoning="\n".join(assessment.reasoning for assessment in assessments),
            evidence="\n".join(assessment.evidence for assessment in assessments),
        )
