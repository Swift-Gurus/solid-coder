"""Verifies the deferred transport continuation contract."""

from unittest import TestCase

from flow_continuation_instruction_building import FlowContinuationInstructionBuilding

from .continuation_guidance_verifying import ContinuationGuidanceVerifying

"""
solid-name: DeferredTransportVerification
solid-category: test-support
solid-description: Verifies the deferred transport continuation contract.
"""


class DeferredTransportVerification(ContinuationGuidanceVerifying):
    def __init__(
        self, builder: FlowContinuationInstructionBuilding, assertions: TestCase
    ) -> None:
        self._builder = builder
        self._assertions = assertions

    def verify(self) -> None:
        instruction = self._builder.build("gate-run")

        self._assertions.assertIn(
            "tools.mcp__solid_coder_flow_engine__flow_next",
            instruction,
        )
        self._assertions.assertIn('run_id: "gate-run"', instruction)
        self._assertions.assertIn("Do not inspect ALL_TOOLS", instruction)
        self._assertions.assertIn("Do not search for tools", instruction)
