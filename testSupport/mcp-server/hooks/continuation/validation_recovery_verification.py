"""Verifies the validation recovery continuation contract."""

from unittest import TestCase

from flow_continuation_instruction_building import FlowContinuationInstructionBuilding

from .continuation_guidance_verifying import ContinuationGuidanceVerifying

"""
solid-name: ValidationRecoveryVerification
solid-category: test-support
solid-description: Verifies the validation recovery continuation contract.
"""


class ValidationRecoveryVerification(ContinuationGuidanceVerifying):
    def __init__(
        self, builder: FlowContinuationInstructionBuilding, assertions: TestCase
    ) -> None:
        self._builder = builder
        self._assertions = assertions

    def verify(self) -> None:
        instruction = self._builder.build("gate-run")

        self._assertions.assertIn(
            "flow_next returns a validation rejection", instruction
        )
        self._assertions.assertIn("accepted assignments are already saved", instruction)
        self._assertions.assertIn("only the pending or rejected subset", instruction)
