"""Validates live DRY scenario wiring without launching models."""

import unittest
from pathlib import Path
from unittest.mock import patch

from review.prepare_review_input import PrepareReviewInput

from testSupport.harness.live_review.assertions.expectation_loader import (
    LiveReviewExpectationLoader,
)
from testSupport.harness.live_selection.catalog import LiveCaseCatalog
from testSupport.harness.principle.harness_factory import HookUtilsTomlLoader
from testSupport.harness.profiles.model_profile_loader import ModelProfileLoader

"""
solid-name: TestDRYLiveScenarios
solid-category: unit-test
solid-spec: [SPEC-040, SPEC-060]
solid-description: Verifies that live DRY cases use the shared review workflow, isolated source project, and normalized file input.
"""


class TestDRYLiveScenarios(unittest.TestCase):
    def setUp(self) -> None:
        root = Path(__file__).resolve().parents[5]
        catalog = LiveCaseCatalog(root, ModelProfileLoader(root, HookUtilsTomlLoader()))
        cases = catalog.cases("live_rule_debug", "codex", "dry")
        if "protocol_scenario" in self._testMethodName:
            definition = next(
                case for case in cases if case.fixture.name == "reviewed.swift"
            )
        elif "identical_wrappers" in self._testMethodName:
            definition = next(
                case for case in cases if case.fixture.stem == "fixture-2"
            )
        else:
            definition = next(
                case for case in cases if case.fixture.stem == "fixture-1"
            )
        self.definition = definition
        self.case = definition.create_case(
            ModelProfileLoader(root, HookUtilsTomlLoader()).load("codex")
        )
        self.case.setUp()
        self.addCleanup(self.case.doCleanups)

    def test_default_scenario_uses_shared_review_preparation(self) -> None:
        scenario = self.case.scenario

        self.assertEqual(scenario.workflow_id, "solid-file-review")
        self.assertIsInstance(scenario.parameters, PrepareReviewInput)
        self.assertEqual(
            scenario.parameters.target.path,
            self.case.execution_project_root / "Sources/ReviewTarget.swift",
        )
        self.assertEqual(self.case.execution_project_root.is_dir(), True)
        self.assertEqual(
            list(self.case.execution_project_root.rglob("*.swift")),
            [scenario.parameters.target.path],
        )

    def test_identical_wrappers_use_shared_runner_with_duplicate_expectations(
        self,
    ) -> None:
        with (
            patch.object(self.case, "_run_scenario") as run,
            patch.object(self.case, "assert_workflow") as validate,
        ):
            self.case.runTest()

        scenario = run.call_args.args[0]
        self.assertEqual(scenario.workflow_id, "solid-file-review")
        self.assertIsInstance(scenario.parameters, PrepareReviewInput)
        self.assertEqual(
            scenario.parameters.target.path,
            self.case.execution_project_root / "Sources/ReviewTarget.swift",
        )
        self.assertEqual(scenario.artifact_scope.scenario, "dry-fixture-2")
        source = self.definition.fixture.read_text(encoding="utf-8")
        self.assertEqual(self.definition.fixture.name, "fixture-2.swift")
        self.assertEqual(
            self.case.scenario.parameters.target.path.read_text(encoding="utf-8"),
            source,
        )
        self.assertIn(source, scenario.model_context)
        expectation = (
            LiveReviewExpectationLoader()
            .load(self.definition.configuration["EXPECTATION_PATHS"][0], "dry")
            .rule
        )
        self.assertEqual([metric.value for metric in expectation.metrics], [0, 0, 2])
        self.assertEqual(
            [metric.severity for metric in expectation.metrics],
            ["COMPLIANT", "COMPLIANT", "SEVERE"],
        )
        self.assertEqual(expectation.final_severity, "SEVERE")
        validate.assert_called_once_with(run.return_value)

    def test_protocol_scenario_uses_the_same_root_and_review_contract(self) -> None:
        with (
            patch.object(self.case, "_run_scenario") as run,
            patch.object(self.case, "assert_workflow"),
        ):
            self.case.runTest()

        scenario = run.call_args.args[0]
        self.assertEqual(scenario.workflow_id, "solid-file-review")
        self.assertIsInstance(scenario.parameters, PrepareReviewInput)
        self.assertEqual(
            scenario.parameters.target.path,
            self.case.execution_project_root / "Sources/ReviewTarget.swift",
        )
        self.assertEqual(self.case.execution_project_root.is_dir(), True)
        self.assertEqual(
            {path.name for path in self.case.execution_project_root.rglob("*.swift")},
            {"ReviewTarget.swift", "existing.swift"},
        )
