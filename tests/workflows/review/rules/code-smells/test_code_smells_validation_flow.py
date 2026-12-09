import sys
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(_PROJECT_ROOT / "mcp-server"))

from testSupport.workflows.review.rules.code_smells.code_smells_validation_scenario import (
    CODE_SMELLS_VALIDATION_SCENARIO,
)
from testSupport.workflows.review.rules.code_smells.code_smells_workflow_runner_factory import (
    CodeSmellsWorkflowRunnerFactory,
)
from testSupport.workflows.review.validation.rule_applicability_contract import (
    RuleApplicabilityContract,
)
from testSupport.workflows.review.validation.rule_audit_contract import (
    RuleAuditContract,
)
from testSupport.workflows.review.validation.rule_scoring_contract import (
    RuleScoringContract,
)
from testSupport.workflows.review.validation.source_identity_rule_workflow_starter_factory import (
    SourceIdentityRuleWorkflowStarterFactory,
)

"""
solid-name: TestCodeSmellsValidationFlow
solid-category: integration-test
solid-spec: [SPEC-039, SPEC-066, SPEC-083]
solid-description: Verifies source-owned candidate coverage, deterministic scoring, and audit against the real bundled Code Smells workflow.
"""


class TestCodeSmellsValidationFlow(
    RuleApplicabilityContract,
    RuleAuditContract,
    RuleScoringContract,
):
    __test__ = True
    PROJECT_ROOT = _PROJECT_ROOT
    SCENARIO = CODE_SMELLS_VALIDATION_SCENARIO
    STARTERS = SourceIdentityRuleWorkflowStarterFactory()
    RUNNERS = CodeSmellsWorkflowRunnerFactory()
