"""Defines the shared setup of SwiftUI rule flow suites."""

from __future__ import annotations

from pathlib import Path

from testSupport.workflows.review.rules.swiftui.swiftui_validation_scenario import (
    SWIFTUI_VALIDATION_SCENARIO,
)
from testSupport.workflows.review.validation.rule_validation_flow_case import (
    RuleValidationFlowCase,
)

"""
solid-name: SwiftUIFlowCase
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Prepares an isolated copy of the SwiftUI rule scenario so each suite can adjust fake classifications without affecting others.
"""


class SwiftUIFlowCase(RuleValidationFlowCase):
    PROJECT_ROOT = Path(__file__).resolve().parents[5]
    SCENARIO = SWIFTUI_VALIDATION_SCENARIO

    def setUp(self) -> None:
        self.SCENARIO = self.SCENARIO.model_copy(deep=True)
        super().setUp()
