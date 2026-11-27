"""Verifies the native transport continuation contract."""

from unittest import TestCase

from flow_continuation_instruction_building import FlowContinuationInstructionBuilding

from .continuation_guidance_verifying import ContinuationGuidanceVerifying

"""
solid-name: NativeTransportVerification
solid-category: unit-test
solid-description: Verifies the native transport continuation contract.
"""


class NativeTransportVerification(ContinuationGuidanceVerifying):
    def __init__(
        self, builder: FlowContinuationInstructionBuilding, assertions: TestCase
    ) -> None:
        self._builder = builder
        self._assertions = assertions

    def verify(self) -> None:
        instruction = self._builder.build("gate-run")

        self._assertions.assertIn("flow_next", instruction)
        self._assertions.assertIn('run_id="gate-run"', instruction)
        self._assertions.assertNotIn("functions.exec", instruction)
