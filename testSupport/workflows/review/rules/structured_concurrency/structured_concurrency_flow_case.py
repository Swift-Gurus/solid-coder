"""Defines the shared setup of Structured Concurrency rule flow suites."""

from __future__ import annotations

from pathlib import Path

from testSupport.workflows.review.rules.structured_concurrency.structured_concurrency_validation_scenario import (
    STRUCTURED_CONCURRENCY_VALIDATION_SCENARIO,
)
from testSupport.workflows.review.validation.rule_validation_flow_case import (
    RuleValidationFlowCase,
)

"""
solid-name: StructuredConcurrencyFlowCase
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Prepares an isolated copy of the Structured Concurrency rule scenario so each suite can adjust fake classifications without affecting others.
"""


class StructuredConcurrencyFlowCase(RuleValidationFlowCase):
    PROJECT_ROOT = Path(__file__).resolve().parents[5]
    SCENARIO = STRUCTURED_CONCURRENCY_VALIDATION_SCENARIO

    def setUp(self) -> None:
        self.SCENARIO = self.SCENARIO.model_copy(deep=True)
        super().setUp()
