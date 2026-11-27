"""Focused aggregate instruction ordering and deduplication checks."""

from collections.abc import Callable
from unittest import TestCase

from harness.aggregate.aggregate_assignment import AggregateAssignment
from harness.aggregate.compiled_aggregate_turn import CompiledAggregateTurn
from harness.output.output_spec import OutputSpec
from harness.step.authored_step_coordinate import AuthoredStepCoordinate

"""
solid-name: AggregateInstructionOrderVerification
solid-category: unit-test
solid-description: Verifies aggregate instruction ordering and deduplication.
"""


class AggregateInstructionOrderVerification:
    def __init__(
        self,
        compile_turn: Callable[[list[AggregateAssignment]], CompiledAggregateTurn],
        assertions: TestCase,
    ) -> None:
        self._compile = compile_turn
        self._assertions = assertions

    def verify_instruction_order(
        self,
    ) -> None:
        inspect = AuthoredStepCoordinate(
            workflow_id="alpha",
            step_id="inspect",
            prompt="Inspect the supplied item.",
            outputs=[OutputSpec(name="analysis", type="data")],
        )
        decide = AuthoredStepCoordinate(
            workflow_id="alpha",
            step_id="decide",
            prompt="Decide whether it passes.",
            outputs=[
                OutputSpec(
                    name="value",
                    type="data",
                    schema={"type": "integer"},
                )
            ],
        )
        assignments = [
            AggregateAssignment(
                item_label="A",
                workflow_alias="alpha_rule",
                instance_id="internal-alpha-1",
                steps=[inspect, decide],
            ),
            AggregateAssignment(
                item_label="B",
                workflow_alias="alpha_rule",
                instance_id="internal-alpha-2",
                steps=[inspect, decide],
            ),
        ]

        compiled = self._compile(assignments)

        self._assertions.assertEqual(compiled.prompt.count(inspect.prompt), 1)
        self._assertions.assertEqual(compiled.prompt.count(decide.prompt), 1)
        self._assertions.assertLess(
            compiled.prompt.index(inspect.prompt), compiled.prompt.index(decide.prompt)
        )
        self._assertions.assertIn("A: alpha_rule", compiled.prompt)
        self._assertions.assertIn("B: alpha_rule", compiled.prompt)
        self._assertions.assertNotIn("internal-alpha-1", compiled.prompt)
        self._assertions.assertNotIn("internal-alpha-2", compiled.prompt)
