"""Focused aggregate exact item and step output contracts checks."""

from collections.abc import Callable
from unittest import TestCase

from harness.aggregate.aggregate_assignment import AggregateAssignment
from harness.aggregate.compiled_aggregate_turn import CompiledAggregateTurn
from harness.output.output_spec import OutputSpec
from harness.step.authored_step_coordinate import AuthoredStepCoordinate

"""
solid-name: AggregateOutputSchemaVerification
solid-category: unit-test
solid-description: Verifies aggregate exact item and step output contracts.
"""


class AggregateOutputSchemaVerification:
    def __init__(
        self,
        compile_turn: Callable[[list[AggregateAssignment]], CompiledAggregateTurn],
        assertions: TestCase,
    ) -> None:
        self._compile = compile_turn
        self._assertions = assertions

    def verify_exact_outputs(self) -> None:
        analyze = AuthoredStepCoordinate(
            workflow_id="alpha",
            step_id="analyze",
            prompt="Analyze.",
            outputs=[
                OutputSpec(
                    name="value",
                    type="data",
                    schema={"type": "object", "required": ["count"]},
                )
            ],
        )
        measure = AuthoredStepCoordinate(
            workflow_id="alpha",
            step_id="measure",
            prompt="Measure.",
            outputs=[
                OutputSpec(
                    name="value",
                    type="data",
                    schema={"type": "integer"},
                )
            ],
        )

        compiled = self._compile(
            [
                AggregateAssignment("Item A", "alpha", "alpha-1", [analyze, measure]),
            ]
        )

        item_schema = compiled.schema["properties"]["Item A"]
        workflow_schema = item_schema["properties"]["alpha"]
        self._assertions.assertEqual(
            set(workflow_schema["required"]),
            {"analyze", "measure"},
        )
        self._assertions.assertEqual(
            workflow_schema["properties"]["analyze"]["properties"]["value"],
            {"type": "object", "required": ["count"]},
        )
        self._assertions.assertEqual(
            workflow_schema["properties"]["measure"]["properties"]["value"],
            {"type": "integer"},
        )
        self._assertions.assertFalse(compiled.schema["additionalProperties"])
        self._assertions.assertFalse(item_schema["additionalProperties"])
        self._assertions.assertFalse(workflow_schema["additionalProperties"])
