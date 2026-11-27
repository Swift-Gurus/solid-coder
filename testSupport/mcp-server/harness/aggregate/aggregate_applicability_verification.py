"""Focused aggregate workflow applicability assignments checks."""

from collections.abc import Callable
from unittest import TestCase

from harness.aggregate.aggregate_assignment import AggregateAssignment
from harness.aggregate.compiled_aggregate_turn import CompiledAggregateTurn
from harness.output.output_spec import OutputSpec
from harness.step.authored_step_coordinate import AuthoredStepCoordinate

"""
solid-name: AggregateApplicabilityVerification
solid-category: unit-test
solid-description: Verifies aggregate workflow applicability assignments.
"""


class AggregateApplicabilityVerification:
    def __init__(
        self,
        compile_turn: Callable[[list[AggregateAssignment]], CompiledAggregateTurn],
        assertions: TestCase,
    ) -> None:
        self._compile = compile_turn
        self._assertions = assertions

    def verify_applicability(self) -> None:
        alpha = AuthoredStepCoordinate(
            workflow_id="alpha",
            step_id="assess",
            prompt="Apply alpha.",
            outputs=[OutputSpec(name="value", type="data")],
        )
        beta = AuthoredStepCoordinate(
            workflow_id="beta",
            step_id="assess",
            prompt="Apply beta.",
            outputs=[OutputSpec(name="value", type="data")],
        )

        compiled = self._compile(
            [
                AggregateAssignment("A", "alpha", "alpha-1", [alpha]),
                AggregateAssignment("B", "alpha", "alpha-2", [alpha]),
                AggregateAssignment("B", "beta", "beta-2", [beta]),
            ]
        )

        self._assertions.assertIn("A: alpha", compiled.prompt)
        self._assertions.assertIn("B: alpha, beta", compiled.prompt)
        self._assertions.assertNotIn("package", compiled.prompt.lower())
        self._assertions.assertNotIn("unit", compiled.prompt.lower())
