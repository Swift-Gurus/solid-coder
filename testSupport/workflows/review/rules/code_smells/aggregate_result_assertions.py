"""Asserts the published outcome of an aggregate Code Smells run."""

import unittest
from pathlib import Path

from harness.review.review_result import ReviewResult

from testSupport.workflows.review.rules.code_smells.aggregate_run_events import (
    AggregateRunEvents,
)

"""
solid-name: AggregateResultAssertions
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Asserts that an aggregate Code Smells run published scored results without exception decisions and prepared each file exactly once.
"""


class AggregateResultAssertions:
    def __init__(
        self,
        case: unittest.TestCase,
        run_directory: Path,
        events: AggregateRunEvents,
    ) -> None:
        self._case = case
        self._run_directory = run_directory
        self._events = events

    def assert_two_files_scored(self) -> None:
        result = ReviewResult.model_validate_json(
            (self._run_directory / "results/review/result.json").read_text()
        )
        self._case.assertEqual(len(result.rule_results), 2)
        for rule in result.rule_results:
            self._case.assertEqual([metric.value for metric in rule.metrics], [1, 2, 1])
            self._case.assertIsNone(rule.exception)
        completed = [
            event for event in self._events.read() if event["event"] == "step_completed"
        ]
        for step in ["analyze_source", "select_declarations", "bind_classifications"]:
            self._case.assertEqual(
                sum(event.get("local_step_id") == step for event in completed), 2
            )
