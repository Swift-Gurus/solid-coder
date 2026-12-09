import json
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

sys.path.insert(0, str((Path(__file__).resolve().parents[3]) / "mcp-server"))

from harness.review.review_result import ReviewResult
from harness.support.operation_workflow_integration_driver import (
    OperationWorkflowIntegrationDriver,
)

"""
solid-name: TestUndeclaredRuleException
solid-category: integration-test
solid-spec: [SPEC-083]
solid-description: Verifies a rule workflow that declares neither an exception step nor a fixed exception loads, completes, and reports no exception decision.
"""


class TestUndeclaredRuleException(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.driver = OperationWorkflowIntegrationDriver(self.root, [])
        self.driver.write_workflow(
            textwrap.dedent("""
            id: undeclared-exception
            name: Undeclared exception
            max_turns: 5
            rule: {}
            steps:
              - id: measure
                type: metric
                metric_id: TEST-1
                prompt: Measure the target.
                value: {type: integer, minimum: 0}
                scoring:
                  severe: {operator: greater_than_or_equal, value: 1}
        """)
        )
        self.started = self.driver.start()
        self.completed = self.driver.advance(
            {
                self.started.steps[0].instance_id: {
                    "value": 2,
                    "additional_info": {
                        "reasoning": "Two observations.",
                        "evidence": "Source lines 1-2.",
                    },
                }
            }
        )
        self.run = self.root / "runs" / self.started.run_id

    def test_rule_without_any_exception_source_completes_and_scores(self) -> None:
        self.assertEqual([step.step_id for step in self.started.steps], ["measure"])
        self.assertEqual(self.completed.status, "done", self.completed.error)
        result = ReviewResult.model_validate_json(
            (self.run / "results/review/result.json").read_text()
        )
        self.assertEqual(result.rule_results[0].severity, "SEVERE")

    def test_result_carries_no_exception_decision(self) -> None:
        result = ReviewResult.model_validate_json(
            (self.run / "results/review/result.json").read_text()
        )
        self.assertIsNone(result.rule_results[0].exception)

    def test_no_exception_audit_event_is_published(self) -> None:
        events = [
            json.loads(line)
            for line in (self.run / "events.jsonl").read_text().splitlines()
        ]
        self.assertEqual(
            sum(event["event"] == "exception_classified" for event in events), 0
        )
