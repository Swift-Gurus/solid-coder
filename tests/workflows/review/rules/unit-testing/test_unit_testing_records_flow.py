from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "mcp-server"))

from testSupport.workflows.review.rules.unit_testing.unit_testing_flow_case import (
    UnitTestingFlowCase,
)

"""
solid-name: TestUnitTestingRecordsFlow
solid-category: integration-test
solid-spec: [SPEC-039, SPEC-055, SPEC-083]
solid-description: Verifies unit testing framework scoring and that audit records reproduce the model classifications.
"""


class TestUnitTestingRecordsFlow(UnitTestingFlowCase):
    __test__ = True

    def test_ui_framework_allowance_does_not_exempt_other_metrics(self) -> None:
        self.SCENARIO.analysis[11].output["frameworks"][0]["uses_xcui_application"] = (
            True
        )
        result = self.harness.results.rule_result(self.harness.runner.complete().run_id)
        self.assertEqual(result.metrics[11].value, 0)
        self.assertEqual(result.metrics[0].value, 1)
        self.assertEqual(result.severity, "SEVERE")

    def test_preserves_record_assessments_and_empty_collection_summaries(
        self,
    ) -> None:
        result = self.harness.results.rule_result(self.harness.runner.complete().run_id)
        outputs = {
            analysis.step_id: analysis.output for analysis in self.SCENARIO.analysis
        }
        for metric in result.metrics:
            with self.subTest(observation=metric.observation_id):
                source = outputs[metric.derivation.source.step_id]
                records = source[metric.derivation.source.output_name]
                selected = [
                    records[index] for index in metric.derivation.matched_indexes
                ] or records
                expected = (
                    {
                        field: "\n".join(
                            f"{record['location']}: {record[field]}"
                            for record in selected
                        )
                        for field in ("reasoning", "evidence")
                    }
                    if records
                    else source["additional_info"]
                )
                self.assertEqual(
                    metric.additional_info.reasoning, expected["reasoning"]
                )
                self.assertEqual(metric.additional_info.evidence, expected["evidence"])
                self.assertNotIn("matched indexes", metric.additional_info.evidence)
        phases = next(
            metric for metric in result.metrics if metric.observation_id == "phases"
        )
        self.assertEqual(phases.derivation.source_size, 3)
        self.assertEqual(phases.derivation.matched_indexes, [])
        waiting = next(
            metric for metric in result.metrics if metric.observation_id == "waiting"
        )
        self.assertEqual(waiting.derivation.source_size, 0)
        self.assertEqual(waiting.derivation.matched_indexes, [])
        logic = next(
            metric for metric in result.metrics if metric.observation_id == "logic"
        )
        self.assertEqual(logic.derivation.matched_indexes, [0])
        self.assertEqual(logic.derivation.distinct_indexes, [0])
