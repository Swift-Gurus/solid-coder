from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "mcp-server"))

from testSupport.workflows.review.rules.swiftui.swiftui_flow_case import (
    SwiftUIFlowCase,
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
solid-name: TestSwiftUIValidationFlow
solid-category: integration-test
solid-spec: [SPEC-039, SPEC-055, SPEC-057, SPEC-083]
solid-description: Verifies SwiftUI rule applicability, exposed steps, exception handling, audited metrics, and deterministic scoring.
"""


class TestSwiftUIValidationFlow(
    RulePromptContract,
    RuleApplicabilityContract,
    RuleAuditContract,
    RuleScoringContract,
    RuleExceptionContract,
    SwiftUIFlowCase,
):
    __test__ = True
