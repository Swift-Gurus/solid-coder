"""Asserts the shared-state classification step receives the test type context."""

import unittest

from harness.flow.flow_next_result import FlowNextResult
from harness.flow.flow_start_result import FlowStartResult
from harness.run.flow_run_orchestrating import FlowRunOrchestrating

from testSupport.workflows.review.validation.rule_validation_scenario import (
    RuleValidationScenario,
)

"""
solid-name: UnitTestingStateContextAssertions
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Asserts that the shared-state classification of the Unit Testing rule is presented only after the test types are known and carries them as context.
"""


class UnitTestingStateContextAssertions:
    def __init__(
        self,
        case: unittest.TestCase,
        scenario: RuleValidationScenario,
        orchestrator: FlowRunOrchestrating,
    ) -> None:
        self._case = case
        self._scenario = scenario
        self._orchestrator = orchestrator

    def assert_available_after_test_types(
        self, started: FlowStartResult
    ) -> FlowNextResult:
        step = next(
            step
            for step in started.steps
            if step.step_id.endswith("test_1.classify_test_type")
        )
        current = self._orchestrator.flow_next(
            {step.instance_id: self._scenario.analysis[0].output}
        )
        state = next(
            step
            for step in current.steps
            if step.step_id.endswith("test_1.classify_shared_test_state")
        )
        self._case.assertIn("CheckoutTests.test1", state.prompt)
        self._case.assertIn("UNIT", state.prompt)
        self._case.assertIn("CheckoutTests.test1", state.authored_step.context or "")
        self._case.assertIn("UNIT", state.authored_step.context or "")
        return current
