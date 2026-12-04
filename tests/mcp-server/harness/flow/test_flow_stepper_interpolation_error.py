"""Verifies errors returned by an active workflow turn."""

from harness.flow.flow_stepper_fixture_factory import FlowStepperFixtureFactory
from harness.interpolation.interpolation_error import InterpolationError

"""
solid-name: TestFlowStepperInterpolationError
solid-category: unit-test
solid-spec: [SPEC-027, SPEC-031]
solid-description: Verifies that a workflow turn reports interpolation and execution errors in its response.
"""


class TestFlowStepperInterpolationError:
    def test_returns_clean_error_when_initial_snapshot_interpolation_fails(self):
        fixture = FlowStepperFixtureFactory().make(
            snapshot_error=InterpolationError("bad reference")
        )

        result = fixture.stepper.flow_next()

        assert result.status == "ready"
        assert result.error == "bad reference"
