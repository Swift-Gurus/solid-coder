"""Verifies record evidence selection and empty-collection summary fallback."""

import sys
from pathlib import Path
from unittest.mock import Mock

import pytest
from pydantic import TypeAdapter

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "mcp-server"))

from findings.metric_additional_info import MetricAdditionalInfo
from harness.collection.collection_metric_calculation import CollectionMetricCalculation
from harness.expression.expression_evaluating import ExpressionEvaluating
from harness.metric_assessment.classification_metric_assessment_resolver import (
    ClassificationMetricAssessmentResolver,
)
from harness.metric_assessment.classification_record_assessment_decoder import (
    ClassificationRecordAssessmentDecoder,
)
from harness.metric_assessment.source_metric_assessment_resolver import (
    MetricAssessmentResolving,
    SourceMetricAssessmentResolver,
)
from harness.serialization.list_model_decoder import ListModelDecoder
from harness.serialization.pydantic_type_adapter_decoder import (
    PydanticTypeAdapterDecoder,
)
from harness.step.step_output_reference import StepOutputReference
from harness.workflow.workflow_output_reference import WorkflowOutputReference
from harness.workflow.workflow_run_context import WorkflowRunContext


@pytest.fixture
def assessment_resolver():
    expressions = Mock(spec=ExpressionEvaluating)
    fallback = Mock(spec=MetricAssessmentResolving)
    resolver = ClassificationMetricAssessmentResolver(
        expressions=expressions,
        decoder=ListModelDecoder(
            ClassificationRecordAssessmentDecoder(
                PydanticTypeAdapterDecoder(TypeAdapter(list[MetricAdditionalInfo]))
            )
        ),
        fallback=SourceMetricAssessmentResolver(
            expressions=expressions,
            decoder=PydanticTypeAdapterDecoder(TypeAdapter(list[MetricAdditionalInfo])),
            fallback=fallback,
        ),
    )
    return resolver, expressions, fallback


@pytest.mark.parametrize(
    "source",
    [
        StepOutputReference("classify", "items"),
        WorkflowOutputReference("children", "items"),
    ],
)
def test_matching_records_supply_evidence_without_using_step_summary(
    assessment_resolver, source
):
    resolver, expressions, fallback = assessment_resolver
    expressions.evaluate.return_value = [
        {
            "location": "Suite.first",
            "issues": ["ISSUE"],
            "reasoning": "First reason",
            "evidence": "First source",
        },
        {
            "location": "Suite.excluded",
            "issues": [],
            "reasoning": "Excluded reason",
            "evidence": "Excluded source",
        },
        {
            "location": "Suite.last",
            "additional_info": {"reasoning": "Last reason", "evidence": "Last source"},
        },
    ]
    calculation = CollectionMetricCalculation(
        source=source, source_size=3, matched_indexes=[0, 2]
    )
    context = WorkflowRunContext()

    result = resolver.resolve(calculation, context)

    assert result == MetricAdditionalInfo(
        reasoning="Suite.first: First reason\nSuite.last: Last reason",
        evidence="Suite.first: First source\nSuite.last: Last source",
    )
    expressions.evaluate.assert_called_once_with(source.expression.value, context)
    fallback.resolve.assert_not_called()


def test_compliant_inspected_records_supply_their_own_evidence(assessment_resolver):
    resolver, expressions, fallback = assessment_resolver
    expressions.evaluate.return_value = [
        {
            "location": "Suite.test_whenReady_returnsValue",
            "issues": [],
            "reasoning": "The name states the scenario and result.",
            "evidence": "test_whenReady_returnsValue",
        }
    ]
    calculation = CollectionMetricCalculation(
        source=StepOutputReference("classify", "items"), source_size=1
    )

    result = resolver.resolve(calculation, WorkflowRunContext())

    assert (
        result.evidence
        == "Suite.test_whenReady_returnsValue: test_whenReady_returnsValue"
    )
    assert (
        result.reasoning
        == "Suite.test_whenReady_returnsValue: The name states the scenario and result."
    )
    assert expressions.evaluate.call_count == 1
    fallback.resolve.assert_not_called()


@pytest.mark.parametrize(
    "entries",
    [[], ["one", 2], [{"classification": "DETACHED"}], [{"evidence": [{"line": 1}]}]],
)
def test_empty_or_unaudited_collections_preserve_source_summary(
    assessment_resolver, entries
):
    resolver, expressions, fallback = assessment_resolver
    summary = {
        "reasoning": "The source was inspected.",
        "evidence": "Source declaration.",
    }
    expressions.evaluate.side_effect = [entries, summary]
    calculation = CollectionMetricCalculation(
        source=StepOutputReference("classify", "items"), source_size=len(entries)
    )

    result = resolver.resolve(calculation, WorkflowRunContext())

    assert result == MetricAdditionalInfo(**summary)
    fallback.resolve.assert_not_called()
