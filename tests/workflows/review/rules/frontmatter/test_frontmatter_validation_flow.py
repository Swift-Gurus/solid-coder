from __future__ import annotations

import sys
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(_PROJECT_ROOT / "mcp-server"))

from testSupport.workflows.review.rules.frontmatter.frontmatter_validation_scenario import (
    FRONTMATTER_VALIDATION_SCENARIO,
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
solid-name: TestFrontmatterValidationFlow
solid-category: integration-test
solid-spec: [SPEC-039, SPEC-055, SPEC-083]
solid-description: Verifies file-scoped frontmatter applicability, scalar scoring, and audited results.
"""


class TestFrontmatterValidationFlow(
    RuleApplicabilityContract,
    RuleAuditContract,
    RuleScoringContract,
):
    __test__ = True
    PROJECT_ROOT = _PROJECT_ROOT
    SCENARIO = FRONTMATTER_VALIDATION_SCENARIO
    STARTERS = SourceIdentityRuleWorkflowStarterFactory()
