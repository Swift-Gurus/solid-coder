from __future__ import annotations

import sys
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(_PROJECT_ROOT / "mcp-server"))

from testSupport.workflows.review.rules.srp.srp_validation_scenario import (
    SRP_VALIDATION_SCENARIO,
)
from testSupport.workflows.review.validation.rule_aggregate_completion_contract import (
    RuleAggregateCompletionContract,
)
from testSupport.workflows.review.validation.rule_applicability_contract import (
    RuleApplicabilityContract,
)
from testSupport.workflows.review.validation.rule_audit_contract import (
    RuleAuditContract,
)
from testSupport.workflows.review.validation.rule_prompt_contract import (
    RulePromptContract,
)
from testSupport.workflows.review.validation.rule_scoring_contract import (
    RuleScoringContract,
)

"""
solid-name: TestSRPValidationFlow
solid-category: unit-test
solid-spec: [SPEC-039, SPEC-083]
solid-description: Verifies packaged SRP validation, scoring, audit, and single-turn aggregate completion against the shared executable rule contracts.
"""


class TestSRPValidationFlow(
    RuleAggregateCompletionContract,
    RulePromptContract,
    RuleApplicabilityContract,
    RuleAuditContract,
    RuleScoringContract,
):
    __test__ = True
    PROJECT_ROOT = _PROJECT_ROOT
    SCENARIO = SRP_VALIDATION_SCENARIO
