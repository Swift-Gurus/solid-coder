import sys
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(_PROJECT_ROOT / "mcp-server"))
sys.path.insert(0, str(_PROJECT_ROOT / "testSupport/harness"))

from testSupport.workflows.review.rules.isp.isp_validation_scenario import (
    ISP_VALIDATION_SCENARIO,
)
from testSupport.workflows.review.rules.isp.isp_workflow_runner_factory import (
    IspWorkflowRunnerFactory,
)
from testSupport.workflows.review.rules.isp.isp_workflow_starter_factory import (
    IspWorkflowStarterFactory,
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
solid-name: TestISPValidationFlow
solid-category: integration-test
solid-spec: [SPEC-039, SPEC-057, SPEC-083]
solid-description: Verifies interface-segregation rule applicability, exposed steps, audited metrics, and deterministic scoring through the shared executable rule contracts.
"""


class TestISPValidationFlow(
    RulePromptContract,
    RuleApplicabilityContract,
    RuleAuditContract,
    RuleScoringContract,
    RuleExceptionContract,
):
    __test__ = True
    PROJECT_ROOT = _PROJECT_ROOT
    SCENARIO = ISP_VALIDATION_SCENARIO
    STARTERS = IspWorkflowStarterFactory()
    RUNNERS = IspWorkflowRunnerFactory()
