"""Creates starters for the LSP rule from analyzed fixture source."""

from testSupport.workflows.review.rules.lsp.lsp_unit_preparer import LspUnitPreparer
from testSupport.workflows.review.validation.parameters_rule_workflow_starter import (
    ParametersRuleWorkflowStarter,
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

"""
solid-name: LspWorkflowStarterFactory
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Creates workflow starters for Liskov substitution validation from analyzed source with prepared source context.
"""


class LspWorkflowStarterFactory(RuleWorkflowStarterMaking):
    def make(self, context: RuleValidationContext) -> RuleWorkflowStarting:
        scenario = context.scenario
        prepared = LspUnitPreparer(context.project_root).prepare(
            scenario.fixture_path.read_text(encoding="utf-8"),
            "Fixture.swift",
            {"LiveStreamPlayer"},
        )
        return ParametersRuleWorkflowStarter(
            context.orchestrator, scenario.workflow_id, prepared
        )
