"""Verifies the script recovery continuation contract."""

from unittest import TestCase

from flow_continuation_instruction_building import FlowContinuationInstructionBuilding

from .continuation_guidance_verifying import ContinuationGuidanceVerifying

"""
solid-name: ScriptRecoveryVerification
solid-category: test-support
solid-description: Verifies the script recovery continuation contract.
"""


class ScriptRecoveryVerification(ContinuationGuidanceVerifying):
    def __init__(
        self, builder: FlowContinuationInstructionBuilding, assertions: TestCase
    ) -> None:
        self._builder = builder
        self._assertions = assertions

    def verify(self) -> None:
        instruction = self._builder.build("gate-run")

        self._assertions.assertIn("did not reach flow_next", instruction)
        self._assertions.assertIn("same run_id", instruction)
        self._assertions.assertIn("Do not call flow_start", instruction)
        self._assertions.assertIn(
            "reconstruct the complete outputs object", instruction
        )
        self._assertions.assertIn("Call flow_next once", instruction)
