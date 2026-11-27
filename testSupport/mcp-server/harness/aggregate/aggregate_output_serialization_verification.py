"""Focused aggregate unconstrained data and file output serialization checks."""

from collections.abc import Callable
from unittest import TestCase

from harness.aggregate.aggregate_assignment import AggregateAssignment
from harness.aggregate.compiled_aggregate_turn import CompiledAggregateTurn
from harness.output.output_spec import OutputSpec
from harness.step.authored_step_coordinate import AuthoredStepCoordinate

"""
solid-name: AggregateOutputSerializationVerification
solid-category: unit-test
solid-description: Verifies aggregate unconstrained data and file output serialization.
"""


class AggregateOutputSerializationVerification:
    def __init__(
        self,
        compile_turn: Callable[[list[AggregateAssignment]], CompiledAggregateTurn],
        assertions: TestCase,
    ) -> None:
        self._compile = compile_turn
        self._assertions = assertions

    def verify_output_serialization(self) -> None:
        collect = AuthoredStepCoordinate(
            workflow_id="alpha",
            step_id="collect",
            prompt="Collect.",
            outputs=[
                OutputSpec(name="value", type="data"),
                OutputSpec(name="artifact", type="file"),
            ],
        )

        compiled = self._compile(
            [
                AggregateAssignment("Item A", "alpha", "alpha-1", [collect]),
            ]
        )
        outputs = compiled.schema["properties"]["Item A"]["properties"]["alpha"][
            "properties"
        ]["collect"]["properties"]

        self._assertions.assertEqual(outputs["value"], {})
        self._assertions.assertEqual(outputs["artifact"], {"type": "string"})
