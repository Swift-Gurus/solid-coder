"""Verifies scoped reference mapping preserves condition meaning."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "mcp-server"))

from harness.condition.all_condition import AllCondition
from harness.condition.any_condition import AnyCondition
from harness.condition.comparison_condition import ComparisonCondition
from harness.condition.condition_operator import ConditionOperator
from harness.condition.not_condition import NotCondition
from harness.step.step_output_path_parser import StepOutputPathParser
from harness.step.step_output_reference import StepOutputReference
from harness.step.step_output_reference_parser import StepOutputReferenceParser
from harness.step.step_reference_expression_mapper import StepReferenceExpressionMapper
from harness.workflow.workflow_expression import WorkflowExpression


@pytest.mark.parametrize(
    "reference",
    ["params.enabled", "item.selected", "steps.external.outputs.result.status"],
)
def test_nested_compositions_preserve_unmapped_scopes_and_comparison_values(reference):
    mapper = StepReferenceExpressionMapper(
        StepOutputPathParser(StepOutputReferenceParser())
    )
    original_reference = WorkflowExpression("steps.inspect.outputs.result.status")
    mapped_reference = WorkflowExpression("steps.child.inspect.outputs.result.status")
    expected_value = "{{steps.inspect.outputs.result.status}}"
    original = ComparisonCondition(
        original_reference, ConditionOperator.EQUALS, expected_value
    )
    mapped = ComparisonCondition(
        mapped_reference, ConditionOperator.EQUALS, expected_value
    )
    unchanged = ComparisonCondition(
        WorkflowExpression(reference), ConditionOperator.EQUALS, True
    )
    condition = AllCondition(
        (original, AnyCondition((NotCondition(original), unchanged)))
    )
    expected = AllCondition((mapped, AnyCondition((NotCondition(mapped), unchanged))))

    assert condition.map_references(mapper, {"inspect": "child.inspect"}) == expected
    assert expected.map_references(mapper, {"child.inspect": "inspect"}) == condition


def test_path_parser_preserves_nested_fields_in_typed_reference():
    parser = StepOutputPathParser(StepOutputReferenceParser())
    reference = parser.parse("steps.child.inspect.outputs.result.details.status")
    assert reference == StepOutputReference(
        "child.inspect", "result", ("details", "status")
    )
    assert reference.expression == WorkflowExpression(
        "steps.child.inspect.outputs.result.details.status"
    )
