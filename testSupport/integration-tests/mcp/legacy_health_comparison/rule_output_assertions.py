"""Verifies mapped legacy rule results without changing expectations."""

import json
import unittest
from collections.abc import Callable
from pathlib import Path

from findings.batch_submission import BatchSubmission
from findings.review_violation import ReviewViolation

from testSupport.workflows.review.expectations.live_rule_validation_expectation import (
    LiveRuleValidationExpectation,
)

"""
solid-name: LegacyRuleOutputAssertions
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Verifies expected legacy rule metrics, evidence and severity.
"""


class LegacyRuleOutputAssertions:
    def __init__(
        self,
        assertions: unittest.TestCase,
        parse_expectation: Callable[[object], LiveRuleValidationExpectation],
        build: Callable[[object], BatchSubmission],
        violations: Callable[[object], tuple[ReviewViolation, ...]],
    ) -> None:
        self._assertions = assertions
        self._parse_expectation = parse_expectation
        self._build = build
        self._violations = violations

    def verify(
        self, health_directory: Path, expected: object | None, expected_unit_name: str
    ) -> None:
        expectation = (
            self._parse_expectation(expected) if expected is not None else None
        )
        if expectation is None:
            return
        output_path = health_directory / expectation.workflow_id / "review-output.json"
        self._assertions.assertTrue(output_path.is_file())
        raw_output = json.loads(output_path.read_text(encoding="utf-8"))
        submission = self._build({expectation.workflow_id: raw_output})
        self._assertions.assertEqual(len(submission.principles), 1)
        reviewed_files = submission.principles[0].output.files
        self._assertions.assertEqual(len(reviewed_files), 1)
        reviewed_units = reviewed_files[0].units
        if expected_unit_name:
            unit = next(
                candidate
                for candidate in reviewed_units
                if candidate.name == expected_unit_name
            )
        else:
            self._assertions.assertEqual(len(reviewed_units), 1)
            unit = reviewed_units[0]
        raw_unit = next(
            candidate
            for candidate in raw_output["files"][0]["units"]
            if candidate["unit_name"] == unit.name
        )
        violations = self._violations(raw_unit.get("violations", []))
        principle_metrics = next(
            metrics
            for metrics in unit.metrics
            if metrics.principle == expectation.workflow_id
        )
        for expected_metric in expectation.metrics:
            measurement = next(
                value
                for value in principle_metrics.values
                if value.name == expected_metric.step_id
            )
            self._assertions.assertEqual(measurement.value, expected_metric.value)
            self._assertions.assertEqual(
                measurement.is_exception,
                expectation.is_exception,
            )
            self._assertions.assertTrue(measurement.additional_info.reasoning)
            self._assertions.assertTrue(measurement.additional_info.evidence)
            violation = next(
                (
                    candidate
                    for candidate in violations
                    if candidate.rule_id == expected_metric.metric_id
                ),
                None,
            )
            if expected_metric.severity == "COMPLIANT":
                self._assertions.assertIsNone(violation)
            else:
                self._assertions.assertIsNotNone(violation)
                self._assertions.assertEqual(
                    violation.severity, expected_metric.severity
                )
