"""Coordinates independent aggregate compiler verification roles."""

import unittest
from importlib import import_module

AggregateTurnVerificationFactory = import_module(
    "testSupport.mcp-server.harness.aggregate.aggregate_turn_verification_factory"
).AggregateTurnVerificationFactory


"""
solid-name: TestAggregateTurnCompiler
solid-category: unit-test
solid-spec: [SPEC-045]
solid-description: Delegates aggregate compiler checks to independent verification roles.
"""


class TestAggregateTurnCompiler(unittest.TestCase):
    def setUp(self) -> None:
        self._checks = AggregateTurnVerificationFactory().make(self)

    def test_renders_ordered_authored_sections_once_for_repeated_assignments(
        self,
    ) -> None:
        self._checks.instruction_order.verify_instruction_order()

    def test_renders_generic_applicability_matrix_for_different_workflows(self) -> None:
        self._checks.applicability.verify_applicability()

    def test_generates_exact_item_workflow_step_output_schema(self) -> None:
        self._checks.schema.verify_exact_outputs()

    def test_serializes_unconstrained_data_and_file_outputs(self) -> None:
        self._checks.serialization.verify_output_serialization()
