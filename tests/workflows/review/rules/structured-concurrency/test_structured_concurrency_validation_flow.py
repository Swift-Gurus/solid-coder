from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "mcp-server"))

from testSupport.workflows.review.rules.structured_concurrency.structured_concurrency_flow_case import (
    StructuredConcurrencyFlowCase,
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
solid-name: TestStructuredConcurrencyValidationFlow
solid-category: integration-test
solid-spec: [SPEC-039, SPEC-055, SPEC-083]
solid-description: Verifies structured concurrency applicability, exposed steps, audited metrics, deterministic scoring, and single-turn aggregate completion through the shared executable rule contracts.
"""


class TestStructuredConcurrencyValidationFlow(
    RuleAggregateCompletionContract,
    RulePromptContract,
    RuleApplicabilityContract,
    RuleAuditContract,
    RuleScoringContract,
    StructuredConcurrencyFlowCase,
):
    __test__ = True
