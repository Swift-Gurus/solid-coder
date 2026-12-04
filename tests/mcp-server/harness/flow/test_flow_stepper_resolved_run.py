"""Verifies the resolved workflow context and frontier for a continuing run."""

from pathlib import Path
from unittest.mock import call

from harness.flow.flow_stepper_fixture_factory import FlowStepperFixtureFactory

"""
solid-name: TestFlowStepperResolvedRun
solid-category: unit-test
solid-spec: [SPEC-027, SPEC-031]
solid-description: Verifies that active run context reaches execution and yields the next ready workflow steps.
"""


class TestFlowStepperResolvedRun:
    def test_calls_execution_and_readiness_coordinator_with_the_located_run_and_flow_def(
        self,
    ):
        fixture = FlowStepperFixtureFactory().make()

        fixture.stepper.flow_next({"step-a-1": {}})

        assert fixture.execution.coordinate.call_args_list == [
            call(Path("/runs"), "run-1", "/runs/run-1/events.jsonl", fixture.flow, {})
        ]
