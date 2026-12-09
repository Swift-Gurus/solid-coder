"""Tests health assessment of rules that declare no exception."""

import sys
import unittest
from importlib import import_module
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "hooks"))

import_module("_path_bootstrap")
from health_review_assessor import HealthReviewAssessor
from scored_review_violation_selector import ScoredReviewViolationSelector

from testSupport.harness.rule.undeclared_exception_review_fixture import (
    UndeclaredExceptionReviewFixture,
)

UndeclaredExceptionAssessment = import_module(
    "testSupport.mcp-server.health.undeclared_exception_assessment"
).UndeclaredExceptionAssessment

"""
solid-name: TestUndeclaredExceptionHealth
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Verifies the health gate assesses a rule without an exception decision as not excepted, blocking writes unless its unit is a verified new interface.
"""


class TestUndeclaredExceptionHealth(unittest.TestCase):
    def setUp(self) -> None:
        self.assessment = UndeclaredExceptionAssessment(
            UndeclaredExceptionReviewFixture(),
            HealthReviewAssessor(ScoredReviewViolationSelector()),
        )

    def test_unverified_unit_blocks_write(self) -> None:
        outcome = self.assessment.assess(verified=False)

        self.assertTrue(outcome.unavailable_metrics[0].blocks_write)

    def test_unverified_unit_is_not_excepted_and_records_no_decision(self) -> None:
        outcome = self.assessment.assess(verified=False)

        exception = outcome.unavailable_metrics[0].exception
        self.assertFalse(exception.is_excepted)
        self.assertIsNone(exception.decision)

    def test_verified_interface_unit_does_not_block_write(self) -> None:
        outcome = self.assessment.assess(verified=True)

        self.assertFalse(outcome.unavailable_metrics[0].blocks_write)
