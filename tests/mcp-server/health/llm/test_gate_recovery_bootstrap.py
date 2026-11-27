"""Checks recovery guidance at the production child-session bootstrap boundary."""

import tempfile
import unittest
from importlib import import_module
from pathlib import Path

GateBootstrapFixtureFactory = import_module(
    "testSupport.mcp-server.health.llm.gate_bootstrap_fixture_factory"
).GateBootstrapFixtureFactory

"""
solid-name: TestGateRecoveryBootstrap
solid-category: integration-test
solid-description: Verifies constructed review sessions retain validation recovery instructions.
"""


class TestGateRecoveryBootstrap(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.factory = GateBootstrapFixtureFactory()

    def test_native_clients_receive_same_run_recovery_contract(self) -> None:
        for backend in ("codex", "claude"):
            with self.subTest(backend=backend):
                prompt = self.factory.make(self.root, backend).build(
                    content="struct Example {}",
                    path=str(self.root / "Example.swift"),
                    parent_session_id="parent",
                    run_id="existing-run",
                    first_step="Classify the supplied source.",
                )
                self.assertIn("existing-run", prompt)
                self.assertNotIn("functions.exec", prompt)
                for requirement in (
                    "validation rejection",
                    "same model session",
                    "pending or rejected",
                    "complete aggregate",
                    "terminal failure",
                ):
                    self.assertIn(requirement, prompt.lower())
