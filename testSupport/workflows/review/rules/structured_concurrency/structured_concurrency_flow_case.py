"""Defines the shared setup of Structured Concurrency rule flow suites."""

from __future__ import annotations

from pathlib import Path

from testSupport.workflows.review.rules.structured_concurrency.structured_concurrency_validation_scenario import (
    STRUCTURED_CONCURRENCY_VALIDATION_SCENARIO,
)
from testSupport.workflows.review.validation.isolated_scenario_flow_case import (
    IsolatedScenarioFlowCase,
)

"""
solid-name: StructuredConcurrencyFlowCase
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Supplies the Structured Concurrency rule scenario and project root to its flow suites, with per-test isolation inherited from IsolatedScenarioFlowCase.
"""


class StructuredConcurrencyFlowCase(IsolatedScenarioFlowCase):
    PROJECT_ROOT = Path(__file__).resolve().parents[5]
    SCENARIO = STRUCTURED_CONCURRENCY_VALIDATION_SCENARIO
