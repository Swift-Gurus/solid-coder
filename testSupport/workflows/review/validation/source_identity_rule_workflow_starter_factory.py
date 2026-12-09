"""Creates starters for rules reviewing inline source text."""

from testSupport.workflows.review.validation.rule_review_unit_fixture import (
    RuleReviewUnitFixture,
)
from testSupport.workflows.review.validation.rule_validation_context import (
    RuleValidationContext,
)
from testSupport.workflows.review.validation.rule_workflow_starter_making import (
    RuleWorkflowStarterMaking,
)
from testSupport.workflows.review.validation.rule_workflow_starting import (
    RuleWorkflowStarting,
)
from testSupport.workflows.review.validation.source_identity_rule_workflow_starter import (
    SourceIdentityRuleWorkflowStarter,
)

"""
solid-name: SourceIdentityRuleWorkflowStarterFactory
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Creates workflow starters for file-scoped rules that review the canonical fixture source supplied inline.
"""


class SourceIdentityRuleWorkflowStarterFactory(RuleWorkflowStarterMaking):
    def make(self, context: RuleValidationContext) -> RuleWorkflowStarting:
        scenario = context.scenario
        return SourceIdentityRuleWorkflowStarter(
            context.orchestrator,
            scenario.workflow_id,
            RuleReviewUnitFixture(
                name=f"{scenario.workflow_id}-fixture-unit",
                source=scenario.fixture_path.read_text(encoding="utf-8"),
            ),
            context.project_root / "Unwritten.swift",
        )
