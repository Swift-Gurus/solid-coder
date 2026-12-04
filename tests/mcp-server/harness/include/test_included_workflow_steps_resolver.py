"""Tests materializing one item-scoped included workflow DAG."""

from __future__ import annotations

import sys
import unittest
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str((Path(__file__).resolve().parents[4]) / "mcp-server"))

from harness.collection.collection_metric_calculation import CollectionMetricCalculation
from harness.collection.collection_metric_reducer import CollectionMetricReducer
from harness.collection.collection_metric_reducer_type import (
    CollectionMetricReducerType,
)
from harness.condition.comparison_condition import ComparisonCondition
from harness.condition.condition_operator import ConditionOperator
from harness.include.include_alias_group import IncludeAliasGroup
from harness.include.included_workflow_dependencies_resolver import (
    IncludedWorkflowDependenciesResolver,
)
from harness.include.included_workflow_instance import IncludedWorkflowInstance
from harness.include.included_workflow_invocation_context_builder import (
    IncludedWorkflowInvocationContextBuilder,
)
from harness.include.included_workflow_step_identities import (
    IncludedWorkflowStepIdentities,
)
from harness.include.included_workflow_step_identity import IncludedWorkflowStepIdentity
from harness.include.included_workflow_step_identity_resolver import (
    IncludedWorkflowStepIdentityResolver,
)
from harness.include.included_workflow_steps_resolver import (
    IncludedWorkflowStepsResolver,
)
from harness.metric.included_metric_calculation_resolver import (
    IncludedMetricCalculationResolver,
)
from harness.models import StepDef
from harness.step.step_output_path_parser import StepOutputPathParser
from harness.step.step_output_reference import StepOutputReference
from harness.step.step_output_reference_parser import StepOutputReferenceParser
from harness.step.step_reference_expression_mapper import StepReferenceExpressionMapper
from harness.workflow.resolved_workflow_context_value import (
    ResolvedWorkflowContextValue,
)
from harness.workflow.workflow_context_value import WorkflowContextValue
from harness.workflow.workflow_context_values import WorkflowContextValues
from harness.workflow.workflow_expression import WorkflowExpression
from harness.workflow.workflow_run_context import WorkflowRunContext


@dataclass(frozen=True)
class ReviewUnit:
    name: str


class StubInputResolver:
    def resolve(self, bindings, context: WorkflowRunContext):
        return WorkflowContextValues(
            entries=[
                WorkflowContextValue(
                    name="review_unit",
                    value=context.item.value,
                )
            ]
        )


"""
solid-name: TestIncludedWorkflowStepsResolver
solid-category: unit-test
solid-spec: [SPEC-037]
solid-description: Verifies that every materialized child step retains its owning workflow instance and source-item association.
"""


class TestIncludedWorkflowStepsResolver(unittest.TestCase):
    def test_associates_each_child_step_with_its_source_item(self) -> None:
        sut = IncludedWorkflowStepsResolver(
            invocation_context=IncludedWorkflowInvocationContextBuilder(
                StubInputResolver()
            ),
            identity_resolver=IncludedWorkflowStepIdentityResolver(),
            dependency_resolver=IncludedWorkflowDependenciesResolver(),
            metric_calculation_resolver=IncludedMetricCalculationResolver(),
            condition_references=StepReferenceExpressionMapper(
                StepOutputPathParser(StepOutputReferenceParser())
            ),
        )
        group = IncludeAliasGroup(
            alias="review",
            member_ids=["review.inspect", "review.report"],
            depends_on=["prepare"],
        )
        source_item = ReviewUnit(name="Beta")

        steps = sut.resolve(
            group=group,
            templates=[
                StepDef(
                    id="review.inspect",
                    prompt="Inspect {{params.review_unit.name}}.",
                ),
                StepDef(
                    id="review.report",
                    prompt="Report {{params.review_unit.name}}.",
                    depends_on=["review.inspect"],
                ),
            ],
            iteration_index=1,
            item=source_item,
            context=WorkflowRunContext(),
        )

        expected_instance = IncludedWorkflowInstance(
            alias="review",
            instance_id="review-2",
            source_index=1,
            source_item=source_item,
            condition_context=WorkflowRunContext(
                item=ResolvedWorkflowContextValue(present=True, value=source_item),
            ),
            inputs=WorkflowContextValues(
                entries=[
                    WorkflowContextValue(
                        name="review_unit",
                        value=source_item,
                    )
                ]
            ),
            steps=IncludedWorkflowStepIdentities(
                entries=[
                    IncludedWorkflowStepIdentity(
                        declaration_id="review.inspect",
                        local_step_id="inspect",
                        execution_step_id="review-2.inspect",
                    ),
                    IncludedWorkflowStepIdentity(
                        declaration_id="review.report",
                        local_step_id="report",
                        execution_step_id="review-2.report",
                    ),
                ]
            ),
        )
        self.assertEqual(
            [step.workflow_instance for step in steps],
            [expected_instance, expected_instance],
        )
        self.assertEqual(
            [step.id for step in steps], ["review-2.inspect", "review-2.report"]
        )
        self.assertEqual(steps[1].depends_on, ["review-2.inspect"])
        self.assertEqual(
            [step.prompt for step in steps],
            [
                "Inspect {{params.review_unit.name}}.",
                "Report {{params.review_unit.name}}.",
            ],
        )

    def test_preserves_include_and_child_conditions_at_their_own_scopes(self) -> None:
        include_condition = ComparisonCondition(
            reference=WorkflowExpression("item.file_extension"),
            operator=ConditionOperator.EQUALS,
            expected=".swift",
        )
        child_condition = ComparisonCondition(
            reference=WorkflowExpression("item.unit_kind"),
            operator=ConditionOperator.EQUALS,
            expected="struct",
        )
        sut = IncludedWorkflowStepsResolver(
            invocation_context=IncludedWorkflowInvocationContextBuilder(
                StubInputResolver()
            ),
            identity_resolver=IncludedWorkflowStepIdentityResolver(),
            dependency_resolver=IncludedWorkflowDependenciesResolver(),
            metric_calculation_resolver=IncludedMetricCalculationResolver(),
            condition_references=StepReferenceExpressionMapper(
                StepOutputPathParser(StepOutputReferenceParser())
            ),
        )

        steps = sut.resolve(
            group=IncludeAliasGroup(
                alias="review",
                member_ids=["review.inspect"],
                condition=include_condition,
            ),
            templates=[
                StepDef(
                    id="review.inspect",
                    prompt="Inspect the unit.",
                    condition=child_condition,
                )
            ],
            iteration_index=0,
            item=ReviewUnit(name="Dashboard"),
            context=WorkflowRunContext(),
        )

        self.assertEqual(steps[0].condition, child_condition)
        self.assertEqual(
            steps[0].workflow_instance.condition,
            include_condition,
        )

    def test_rebases_collection_metric_source_to_instance_local_identity(self) -> None:
        sut = IncludedWorkflowStepsResolver(
            invocation_context=IncludedWorkflowInvocationContextBuilder(
                StubInputResolver()
            ),
            identity_resolver=IncludedWorkflowStepIdentityResolver(),
            dependency_resolver=IncludedWorkflowDependenciesResolver(),
            metric_calculation_resolver=IncludedMetricCalculationResolver(),
            condition_references=StepReferenceExpressionMapper(
                StepOutputPathParser(StepOutputReferenceParser())
            ),
        )

        steps = sut.resolve(
            group=IncludeAliasGroup(
                alias="review",
                member_ids=["review.analyze", "review.count"],
            ),
            templates=[
                StepDef(id="review.analyze", prompt="Analyze."),
                StepDef(
                    id="review.count",
                    prompt="",
                    depends_on=["review.analyze"],
                    metric_calculation=CollectionMetricCalculation(
                        source=StepOutputReference(
                            step_id="review.analyze",
                            output_name="entries",
                        ),
                        reducer=CollectionMetricReducer(
                            type=CollectionMetricReducerType.MAXIMUM,
                            value=WorkflowExpression("item.depth"),
                        ),
                    ),
                ),
            ],
            iteration_index=0,
            item=ReviewUnit(name="Dashboard"),
            context=WorkflowRunContext(),
        )

        self.assertEqual(
            steps[1].metric_calculation.source,
            StepOutputReference(step_id="analyze", output_name="entries"),
        )
        self.assertEqual(
            steps[1].metric_calculation.reducer,
            CollectionMetricReducer(
                type=CollectionMetricReducerType.MAXIMUM,
                value=WorkflowExpression("item.depth"),
            ),
        )


if __name__ == "__main__":
    unittest.main()
