from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "mcp-server"))

from testSupport.workflows.review.rules.lsp.lsp_flow_case import LspFlowCase

"""
solid-name: TestLSPExceptionFlow
solid-category: integration-test
solid-spec: [SPEC-039, SPEC-055, SPEC-057, SPEC-083]
solid-description: Verifies that a NoOp classification never exempts actual fatal calls and that the Liskov substitution rule declares no rule-wide exception.
"""


class TestLSPExceptionFlow(LspFlowCase):
    __test__ = True

    def test_exception_makes_metric_decisions_compliant_without_hiding_evidence(
        self,
    ) -> None:
        checkpoint = self.harness.runner.complete(is_exception=True)
        result = self.harness.results.rule_result(checkpoint.run_id)
        self.assertIsNone(result.exception)
        self.assertEqual(result.severity, "SEVERE")
        for metric in result.metrics:
            self.assertEqual(
                metric.severity,
                "SEVERE" if metric.observation_id == "fatal_calls" else "COMPLIANT",
            )
            self.assertTrue(metric.additional_info.evidence)
