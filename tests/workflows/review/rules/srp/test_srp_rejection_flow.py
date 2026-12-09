from __future__ import annotations

import sys
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(_PROJECT_ROOT / "mcp-server"))

from testSupport.workflows.review.rules.srp.srp_validation_scenario import (
    SRP_VALIDATION_SCENARIO,
)
from testSupport.workflows.review.validation.rule_validation_flow_case import (
    RuleValidationFlowCase,
)

"""
solid-name: TestSRPRejectionFlow
solid-category: unit-test
solid-spec: [SPEC-039, SPEC-083]
solid-description: Verifies that SRP classifications missing required evidence are rejected while pending work remains.
"""


class TestSRPRejectionFlow(RuleValidationFlowCase):
    __test__ = True
    PROJECT_ROOT = _PROJECT_ROOT
    SCENARIO = SRP_VALIDATION_SCENARIO

    def test_rejects_an_observation_without_required_evidence(self) -> None:
        analysis = self.harness.starter.start()

        rejected = self.harness.orchestrator.flow_next(
            {
                analysis.steps[0].instance_id: {
                    "actions": [
                        {
                            "method": "save",
                            "action": "save",
                            "is_lifecycle": False,
                            "reasoning": "The method persists the supplied data.",
                        }
                    ],
                },
            }
        )

        self.assertEqual(rejected.status, "ready")
        self.assertEqual(
            [step.step_id for step in rejected.steps],
            ["classify_actions", "classify_variable_usage", "classify_stakeholders"],
        )
        self.assertIn("evidence", rejected.steps[0].rejection_reason)
