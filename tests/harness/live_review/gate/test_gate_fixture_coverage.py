"""Checks the single-write contract at the existing gate runner's boundary."""

import unittest
from pathlib import Path
from unittest.mock import create_autospec

from llm_config import LlmConfig

from testSupport.harness.live_review.gate.gate_fixture_context_factory import (
    GateFixtureContextFactory,
)
from testSupport.harness.live_review.gate.gate_fixture_source_inventory import (
    GateFixtureSourceInventory,
)
from testSupport.harness.live_review.gate.gate_write_request_capture import (
    GateWriteRequestCapture,
)
from testSupport.harness.live_review.gate.live_gate_execution_factory import (
    LiveGateExecutionFactory,
)
from testSupport.harness.live_review.gate.live_gate_preparation_factory import (
    LiveGatePreparationFactory,
)
from testSupport.harness.live_review.gate.live_gate_result_verifying import (
    LiveGateResultVerifying,
)
from testSupport.harness.session.live_test_base import LiveTestBase

"""
solid-name: TestGateFixtureCoverage
solid-category: unit-test
solid-description: Verifies each gate case submits one prospective write with supporting files available as context.
"""


class TestGateFixtureCoverage(LiveTestBase, unittest.TestCase):
    def setUp(self) -> None:
        self.contexts = GateFixtureContextFactory(Path(__file__).resolve().parents[4])
        self.inventory = GateFixtureSourceInventory()

    def test_each_case_submits_one_write_with_supporting_context(self) -> None:
        for mode in ("legacy", "workflow"):
            for fixture_number in (1, 2):
                for failed_verification in (False, True):
                    with self.subTest(
                        mode=mode,
                        fixture=fixture_number,
                        failed_verification=failed_verification,
                    ):
                        case = self.contexts.make(self, mode, fixture_number)
                        preparation = LiveGatePreparationFactory().make(case)
                        preparation.prepare()
                        # The injected process only serializes requests; no client runs.
                        case.llm = LlmConfig(backend="llama")
                        expected = {
                            path.relative_to(case.project.root): content
                            for path, content in self.inventory.read(case).items()
                        }
                        self.assertGreater(len(expected), 1)
                        primary = case.project.review_target.relative_to(
                            case.project.root
                        )
                        capture = GateWriteRequestCapture()
                        verification = create_autospec(
                            LiveGateResultVerifying, instance=True
                        )
                        if failed_verification:
                            verification.verify.side_effect = AssertionError(
                                "Injected verification failure"
                            )
                        execution = LiveGateExecutionFactory(capture).make(
                            case, verification
                        )
                        if failed_verification:
                            with self.assertRaises(AssertionError):
                                execution.run()
                        else:
                            execution.run()
                        self.assertEqual(len(capture.sources), 1)
                        actual = {
                            Path(source.virtual_path).relative_to(project): source.text
                            for source, project in zip(
                                capture.sources, capture.roots, strict=True
                            )
                        }
                        self.assertEqual(actual, {primary: expected[primary]})
                        verification.verify.assert_called_once()
                        for source, project, artifacts in zip(
                            capture.sources,
                            capture.roots,
                            capture.artifacts,
                            strict=True,
                        ):
                            relative = Path(source.virtual_path).relative_to(project)
                            snapshot = artifacts / "input-project"
                            self.assertFalse((snapshot / relative).exists())
                            for path, content in expected.items():
                                if path != relative:
                                    self.assertEqual(
                                        (snapshot / path).read_text(), content
                                    )
                            self.assertEqual(
                                (artifacts / "prospective-source.swift").read_text(),
                                source.text,
                            )
                            self.assertTrue(
                                (artifacts / "hook-elapsed-seconds.txt").is_file()
                            )
                            self.assertTrue((artifacts / "hook-stderr.log").is_file())
