"""Assesses the health of a review whose rule declares no exception."""

from health_check_outcome import HealthCheckOutcome
from health_review_assessor import HealthReviewAssessing

from testSupport.harness.rule.undeclared_exception_review_fixture import (
    UndeclaredExceptionReviewFixture,
)

"""
solid-name: UndeclaredExceptionAssessment
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Runs health-gate assessment over a review whose rule declares no exception, with or without a verified new interface.
"""


class UndeclaredExceptionAssessment:
    def __init__(
        self,
        fixture: UndeclaredExceptionReviewFixture,
        assessor: HealthReviewAssessing,
    ) -> None:
        self._fixture = fixture
        self._assessor = assessor

    def assess(self, verified: bool) -> HealthCheckOutcome:
        return self._assessor.assess(
            self._fixture.review(), self._fixture.introductions(verified)
        )
