"""Tests backend-specific flow continuation guidance."""

import unittest
from pathlib import Path

from _path_bootstrap import ensure_on_path

ensure_on_path(
    Path(__file__).resolve().parents[3] / "mcp-server",
    Path(__file__).resolve().parent,
)

from importlib import import_module

ContinuationVerificationFactory = import_module(
    "testSupport.mcp-server.hooks.continuation.continuation_verification_factory"
).ContinuationVerificationFactory

"""
solid-name: TestFlowContinuationInstructionBuilders
solid-category: unit-test
solid-spec: [SPEC-047]
solid-description: Verifies isolated child sessions receive directly callable backend-specific flow guidance.
"""


class TestFlowContinuationInstructionBuilders(unittest.TestCase):
    def setUp(self) -> None:
        self._verification = ContinuationVerificationFactory().make(self)

    def test_codex_instruction_uses_deferred_tool_without_discovery(self) -> None:
        self._verification.deferred_transport.verify()

    def test_codex_instruction_builds_outputs_incrementally(self) -> None:
        self._verification.deferred_assembly.verify()

    def test_codex_instruction_recovers_local_script_failure_in_same_run(self) -> None:
        self._verification.script_recovery.verify()

    def test_codex_instruction_preserves_partial_mcp_recovery_contract(self) -> None:
        self._verification.validation_recovery.verify()

    def test_native_instruction_uses_registered_flow_next_tool(self) -> None:
        self._verification.native_transport.verify()


if __name__ == "__main__":
    unittest.main()
