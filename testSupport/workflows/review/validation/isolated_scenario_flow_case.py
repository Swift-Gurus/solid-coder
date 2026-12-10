"""Defines rule flow suites whose scenario is isolated per test."""

from __future__ import annotations

from testSupport.workflows.review.validation.rule_validation_flow_case import (
    RuleValidationFlowCase,
)

"""
solid-name: IsolatedScenarioFlowCase
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Gives each rule-validation flow test independent scenario state, so a test can adjust its scenario without affecting other tests.
"""


class IsolatedScenarioFlowCase(RuleValidationFlowCase):
    __test__ = False

    def setUp(self) -> None:
        self.SCENARIO = self.SCENARIO.model_copy(deep=True)
        super().setUp()
