"""Creates starters that identify the review unit only by name."""

from testSupport.workflows.review.validation.rule_review_unit_fixture import (
    RuleReviewUnitFixture,
)
from testSupport.workflows.review.validation.rule_validation_context import (
    RuleValidationContext,
)
from testSupport.workflows.review.validation.rule_workflow_starter import (
    RuleWorkflowStarter,
)
from testSupport.workflows.review.validation.rule_workflow_starter_making import (
    RuleWorkflowStarterMaking,
)
from testSupport.workflows.review.validation.rule_workflow_starting import (
    RuleWorkflowStarting,
)

"""
solid-name: NamedRuleWorkflowStarterFactory
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Creates workflow starters for scenarios whose review unit is identified by a generated name and the canonical fixture source.
"""


class NamedRuleWorkflowStarterFactory(RuleWorkflowStarterMaking):
    def make(self, context: RuleValidationContext) -> RuleWorkflowStarting:
        scenario = context.scenario
        return RuleWorkflowStarter(
            context.orchestrator,
            scenario.workflow_id,
            RuleReviewUnitFixture(
                name=f"{scenario.workflow_id}-fixture-unit",
                source=scenario.fixture_path.read_text(encoding="utf-8"),
            ),
        )
