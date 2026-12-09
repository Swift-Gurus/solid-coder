"""Defines the shared setup of Unit Testing rule flow suites."""

from __future__ import annotations

from pathlib import Path

from testSupport.workflows.review.rules.unit_testing.unit_testing_validation_scenario import (
    UNIT_TESTING_VALIDATION_SCENARIO,
)
from testSupport.workflows.review.validation.rule_validation_flow_case import (
    RuleValidationFlowCase,
)

"""
solid-name: UnitTestingFlowCase
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Prepares an isolated copy of the Unit Testing rule scenario so each suite can adjust fake classifications without affecting others.
"""


class UnitTestingFlowCase(RuleValidationFlowCase):
    PROJECT_ROOT = Path(__file__).resolve().parents[5]
    SCENARIO = UNIT_TESTING_VALIDATION_SCENARIO

    def setUp(self) -> None:
        self.SCENARIO = self.SCENARIO.model_copy(deep=True)
        super().setUp()
