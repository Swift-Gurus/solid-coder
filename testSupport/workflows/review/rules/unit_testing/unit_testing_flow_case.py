"""Defines the shared setup of Unit Testing rule flow suites."""

from __future__ import annotations

from pathlib import Path

from testSupport.workflows.review.rules.unit_testing.unit_testing_validation_scenario import (
    UNIT_TESTING_VALIDATION_SCENARIO,
)
from testSupport.workflows.review.validation.isolated_scenario_flow_case import (
    IsolatedScenarioFlowCase,
)

"""
solid-name: UnitTestingFlowCase
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Supplies the Unit Testing rule scenario and project root to its flow suites, with per-test isolation inherited from IsolatedScenarioFlowCase.
"""


class UnitTestingFlowCase(IsolatedScenarioFlowCase):
    PROJECT_ROOT = Path(__file__).resolve().parents[5]
    SCENARIO = UNIT_TESTING_VALIDATION_SCENARIO
