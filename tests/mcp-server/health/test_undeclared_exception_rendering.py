"""Tests health rendering of rules that declare no exception."""

import sys
import unittest
from importlib import import_module
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "hooks"))

import_module("_path_bootstrap")
from health_outcome_renderer import HealthOutcomeRenderer
from health_review_assessor import HealthReviewAssessor
from health_violation_block_formatter import HealthViolationBlockFormatter
from scored_review_violation_selector import ScoredReviewViolationSelector
from unavailable_health_metric_renderer import UnavailableHealthMetricRenderer

from testSupport.harness.rule.undeclared_exception_review_fixture import (
    UndeclaredExceptionReviewFixture,
)

UndeclaredExceptionAssessment = import_module(
    "testSupport.mcp-server.health.undeclared_exception_assessment"
).UndeclaredExceptionAssessment

"""
solid-name: TestUndeclaredExceptionRendering
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Verifies the health gate renders an unverifiable metric of a rule without an exception decision as a not-excepted, not-compliant warning on a verified new interface.
"""


class TestUndeclaredExceptionRendering(unittest.TestCase):
    def setUp(self) -> None:
        self.assessment = UndeclaredExceptionAssessment(
            UndeclaredExceptionReviewFixture(),
            HealthReviewAssessor(ScoredReviewViolationSelector()),
        )
        self.renderer = HealthOutcomeRenderer(
            HealthViolationBlockFormatter(), UnavailableHealthMetricRenderer()
        )

    def test_verified_interface_rule_renders_as_not_excepted_warning(self) -> None:
        decision = self.renderer.render(self.assessment.assess(verified=True))

        self.assertTrue(decision.allow)
        self.assertIn("not compliant", decision.additional_context or "")
