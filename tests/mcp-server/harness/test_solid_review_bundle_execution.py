"""Tests the packaged review bundle through real flow orchestration."""

import json
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[3]
_TEST_HARNESS_ROOT = Path(__file__).resolve().parents[3] / "testSupport/harness"
sys.path.insert(0, str(_PROJECT_ROOT / "mcp-server"))
sys.path.insert(0, str(_TEST_HARNESS_ROOT))

from harness.project_context import ProjectDirectory
from harness.run.flow_run_orchestrator_factory import FlowRunOrchestratorFactory
from harness.run.runs_base_dir_resolver import RunsBaseDirResolver
from review.review_operation_registrations_factory import (
    ReviewOperationRegistrationsFactory,
)
from source.source_operation_registrations_factory import (
    SourceOperationRegistrationsFactory,
)

from testSupport.harness.workflow.bundled_review_rule_policy_writer import (
    BundledReviewRulePolicyWriter,
)
from testSupport.shared.git_fixture.git_working_tree_fixture import (
    GitWorkingTreeFixture,
)

"""
solid-name: TestSolidReviewBundleExecution
solid-category: integration-test
solid-spec: [SPEC-036, SPEC-039, SPEC-041]
solid-description: Proves the packaged review bundle normalizes a buffer, fans out units, activates applicable rules, and supplies shared DRY context.
"""


class TestSolidReviewBundleExecution(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.run_root = Path(temporary.name).resolve()
        GitWorkingTreeFixture(self.run_root).initialize()
        self.target_path = self.run_root / "Profile.swift"
        self.source = textwrap.dedent(
            """
            import SwiftUI

            struct ProfileView: View {
                var body: some View { Text("Profile") }
            }

            actor ProfileStore {
                func load() async {}
            }
            """
        ).lstrip()
        project_directory = ProjectDirectory(path=self.run_root)
        registrations = [
            *SourceOperationRegistrationsFactory(
                project_directory=project_directory,
            ).make(),
            *ReviewOperationRegistrationsFactory().make(project_directory),
        ]
        self.sut = FlowRunOrchestratorFactory(
            base_dir_resolver=RunsBaseDirResolver(project_dir_fn=lambda: self.run_root),
            plugin_root=_PROJECT_ROOT,
            project_directory=project_directory,
            operation_registrations=registrations,
        ).build()

    def test_prospective_text_selects_rules_without_entering_model_prompts(
        self,
    ) -> None:
        started = self._start_review(
            {
                "kind": "text",
                "text": self.source,
                "virtual_path": str(self.target_path),
            }
        )

        self.assertIsNone(started.error, started.error)
        self.assertTrue(started.steps)
        prompts = [step.prompt for step in started.steps]
        self.assertTrue(any("ProfileView" in prompt for prompt in prompts))
        self.assertTrue(any("ProfileStore" in prompt for prompt in prompts))
        self.assertFalse(any("var body: some View" in prompt for prompt in prompts))
        self.assertFalse(any("func load() async" in prompt for prompt in prompts))
        self.assertFalse(any("'code':" in prompt for prompt in prompts))
        self.assertFalse(any("'applicability':" in prompt for prompt in prompts))
        self.assertFalse(any("'tag_evidence':" in prompt for prompt in prompts))
        identities = [step.step_id for step in started.steps]
        self.assertTrue(any("code-smells" in identity for identity in identities))
        self.assertFalse(any("frontmatter" in identity for identity in identities))
        events = [
            json.loads(line)
            for line in (self.run_root / "runs" / self.run_id / "events.jsonl")
            .read_text()
            .splitlines()
        ]
        frontmatter_metrics = [
            event
            for event in events
            if event.get("event") == "step_completed"
            and ".rule_reviews.frontmatter-" in event.get("step_id", "")
            and event.get("metric_derivation") is not None
        ]
        self.assertEqual(
            {
                event["local_step_id"]: event["outputs"]["value"]
                for event in frontmatter_metrics
            },
            {
                "missing_frontmatter_count": 2,
                "name_mismatch_count": 0,
                "invalid_category_count": 0,
                "incorrect_stack_count": 0,
                "bad_description_count": 0,
            },
        )
        self.assertTrue(any("srp" in identity for identity in identities))
        self.assertTrue(any("dry" in identity for identity in identities))
        self.assertTrue(any("swiftui" in identity for identity in identities))
        self.assertTrue(
            any("structured-concurrency" in identity for identity in identities)
        )
        self.assertFalse(any("unit-testing" in identity for identity in identities))
        self.assertFalse(any("ui-testing" in identity for identity in identities))
        self.assertEqual(self._rule_step_count(identities, "code-smells"), 1)
        self.assertEqual(self._rule_step_count(identities, "frontmatter"), 0)
        self.assertEqual(self._rule_step_count(identities, "srp"), 6)
        self.assertEqual(self._rule_step_count(identities, "ocp"), 2)
        self.assertEqual(self._rule_step_count(identities, "lsp"), 2)
        self.assertEqual(self._rule_step_count(identities, "dry"), 2)
        self.assertEqual(self._rule_step_count(identities, "swiftui"), 5)
        self.assertEqual(
            self._rule_step_count(identities, "structured-concurrency"),
            12,
        )

    def test_file_review_applies_project_policy_before_rule_materialization(
        self,
    ) -> None:
        self.target_path.write_text(self.source, encoding="utf-8")
        BundledReviewRulePolicyWriter(
            plugin_root=_PROJECT_ROOT,
            project_root=self.run_root,
        ).write_only("srp")

        started = self._start_review(
            {
                "kind": "file",
                "path": str(self.target_path),
            }
        )

        self.assertIsNone(started.error, started.error)
        identities = [step.step_id for step in started.steps]
        rule_identities = [
            identity for identity in identities if ".rule_reviews." in identity
        ]
        self.assertTrue(rule_identities)
        self.assertTrue(all(".rule_reviews.srp-" in item for item in rule_identities))
        self.assertEqual(self._rule_step_count(rule_identities, "srp"), 6)
        prompts = [step.prompt for step in started.steps]
        self.assertTrue(any("ProfileView" in prompt for prompt in prompts))
        self.assertTrue(any("ProfileStore" in prompt for prompt in prompts))
        self.assertFalse(any("var body: some View" in prompt for prompt in prompts))
        self.assertFalse(any("func load() async" in prompt for prompt in prompts))
        self.assertFalse(any("'code':" in prompt for prompt in prompts))

    def test_aggregate_experiment_presents_three_srp_classifiers_per_unit(self) -> None:
        self.target_path.write_text(self.source, encoding="utf-8")
        BundledReviewRulePolicyWriter(
            plugin_root=_PROJECT_ROOT,
            project_root=self.run_root,
        ).write_only("srp")

        started = self.sut.flow_start(
            "solid-file-review-aggregate",
            params={
                "target": {
                    "kind": "file",
                    "path": str(self.target_path),
                },
                "context_sources": [],
            },
        )

        self.assertIsNone(started.error, started.error)
        identities = [step.step_id for step in started.steps]
        self.assertEqual(self._rule_step_count(identities, "srp"), 6)
        self.assertEqual(
            [
                sum(identity.endswith(f".{classifier}") for identity in identities)
                for classifier in (
                    "classify_actions",
                    "classify_variable_usage",
                    "classify_stakeholders",
                )
            ],
            [2, 2, 2],
        )
        self.assertTrue(all(step.batch is not None for step in started.steps))
        self.assertEqual(
            {step.batch.mode.value for step in started.steps},
            {"aggregate"},
        )

    def _start_review(self, target: dict):
        started = self.sut.flow_start("solid-review")
        self.run_id = started.run_id
        self.assertIsNone(started.error, started.error)
        self.assertEqual(len(started.steps), 1)
        return self.sut.flow_next(
            {
                started.steps[0].instance_id: {
                    "target": target,
                    "context_sources": [],
                }
            }
        )

    @staticmethod
    def _rule_step_count(identities: list[str], rule_id: str) -> int:
        qualification = f".rule_reviews.{rule_id}-"
        return len([identity for identity in identities if qualification in identity])


if __name__ == "__main__":
    unittest.main()
