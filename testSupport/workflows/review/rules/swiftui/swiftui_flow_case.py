"""Defines the shared setup of SwiftUI rule flow suites."""

from __future__ import annotations

from pathlib import Path

from testSupport.workflows.review.rules.swiftui.swiftui_validation_scenario import (
    SWIFTUI_VALIDATION_SCENARIO,
)
from testSupport.workflows.review.validation.isolated_scenario_flow_case import (
    IsolatedScenarioFlowCase,
)

"""
solid-name: SwiftUIFlowCase
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Supplies the SwiftUI rule scenario and project root to its flow suites, with per-test isolation inherited from IsolatedScenarioFlowCase.
"""


class SwiftUIFlowCase(IsolatedScenarioFlowCase):
    PROJECT_ROOT = Path(__file__).resolve().parents[5]
    SCENARIO = SWIFTUI_VALIDATION_SCENARIO
