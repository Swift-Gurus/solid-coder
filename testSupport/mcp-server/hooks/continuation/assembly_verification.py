"""Verifies the deferred assembly continuation contract."""

from unittest import TestCase

from flow_continuation_instruction_building import FlowContinuationInstructionBuilding

from .continuation_guidance_verifying import ContinuationGuidanceVerifying

"""
solid-name: DeferredAssemblyVerification
solid-category: test-support
solid-description: Verifies the deferred assembly continuation contract.
"""


class DeferredAssemblyVerification(ContinuationGuidanceVerifying):
    def __init__(
        self, builder: FlowContinuationInstructionBuilding, assertions: TestCase
    ) -> None:
        self._builder = builder
        self._assertions = assertions

    def verify(self) -> None:
        instruction = self._builder.build("gate-run")

        self._assertions.assertIn("const outputs = {};", instruction)
        self._assertions.assertIn(
            "const assign = (path, value)",
            instruction,
        )
        self._assertions.assertIn(
            "cursor[path[path.length - 1]] = value;",
            instruction,
        )
        self._assertions.assertIn(
            "one assign call for every required schema leaf", instruction
        )
        self._assertions.assertIn('run_id: "gate-run", outputs', instruction)
        self._assertions.assertNotIn(
            '{"<returned-step-id>": <JSON output>}',
            instruction,
        )
