from __future__ import annotations

import sys
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(_PROJECT_ROOT / "mcp-server"))

from testSupport.workflows.review.rules.srp.srp_validation_scenario import (
    SRP_EXCEPTED_SCENARIO,
)
from testSupport.workflows.review.validation.rule_exception_contract import (
    RuleExceptionContract,
)

"""
solid-name: TestSRPExceptionFlow
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Verifies that a protocol-typed coordinator reported as a facade exception by the SRP classification scores every metric with zero items as compliant and records no rule-level exception decision.
"""


class TestSRPExceptionFlow(RuleExceptionContract):
    __test__ = True
    PROJECT_ROOT = _PROJECT_ROOT
    SCENARIO = SRP_EXCEPTED_SCENARIO

    def test_excepted_coordinator_scores_zero_items_without_rule_decision(
        self,
    ) -> None:
        checkpoint = self.harness.runner.complete(is_exception=True)

        result = self.harness.results.rule_result(checkpoint.run_id)

        self.assertEqual(
            [(metric.metric_id, metric.value) for metric in result.metrics],
            [("SRP-1", 0), ("SRP-2", 0), ("SRP-3", 0)],
        )
        self.assertIsNone(result.exception)
