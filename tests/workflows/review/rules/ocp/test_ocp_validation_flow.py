from __future__ import annotations

import sys
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(_PROJECT_ROOT / "mcp-server"))

from testSupport.workflows.review.rules.ocp.ocp_validation_scenario import (
    OCP_VALIDATION_SCENARIO,
)
from testSupport.workflows.review.validation.rule_applicability_contract import (
    RuleApplicabilityContract,
)
from testSupport.workflows.review.validation.rule_audit_contract import (
    RuleAuditContract,
)
from testSupport.workflows.review.validation.rule_exception_contract import (
    RuleExceptionContract,
)
from testSupport.workflows.review.validation.rule_prompt_contract import (
    RulePromptContract,
)
from testSupport.workflows.review.validation.rule_scoring_contract import (
    RuleScoringContract,
)

"""
solid-name: TestOCPValidationFlow
solid-category: integration-test
solid-spec: [SPEC-039, SPEC-079, SPEC-083]
solid-description: Verifies open-closed rule applicability, exposed steps, exception handling, audited metrics, and deterministic scoring.
"""


class TestOCPValidationFlow(
    RulePromptContract,
    RuleApplicabilityContract,
    RuleAuditContract,
    RuleScoringContract,
    RuleExceptionContract,
):
    __test__ = True
    PROJECT_ROOT = _PROJECT_ROOT
    SCENARIO = OCP_VALIDATION_SCENARIO
