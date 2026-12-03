"""Exercises repository-backed LSP relationship classification."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(_PROJECT_ROOT / "mcp-server"))

from harness.project_context import ProjectDirectory
from harness.rule.rule_applicability_context import RuleApplicabilityContext
from harness.run.flow_run_orchestrator_factory import FlowRunOrchestratorFactory
from harness.run.runs_base_dir_resolver import RunsBaseDirResolver
from harness.session.static_session_id_reader import StaticSessionIdReader
from review.normalized_review_unit import NormalizedReviewUnit
from source.file_analysis_source import FileAnalysisSource
from source.prepare_search_targets_input import PrepareSearchTargetsInput
from source.prepare_search_targets_operation_factory import (
    PrepareSearchTargetsOperationFactory,
)
from source.search_target_granularity import SearchTargetGranularity
from source.selected_source_candidate import SelectedSourceCandidate
from source.source_operation_registrations_factory import (
    SourceOperationRegistrationsFactory,
)
from source.source_search_context import SourceSearchContext

from testSupport.shared.git_fixture.git_working_tree_fixture import (
    GitWorkingTreeFixture,
)
from testSupport.workflows.review.validation.rule_prompt_schema_reader import (
    RulePromptSchemaReader,
)

"""
solid-name: TestLSPRepositoryRelationshipFlow
solid-category: integration-test
solid-spec: [SPEC-057]
solid-description: Verifies LSP searches, inspects, classifies, and deterministically counts concrete inheritance violations.
"""


class TestLSPRepositoryRelationshipFlow(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.run_root = Path(temporary.name).resolve()
        GitWorkingTreeFixture(self.run_root).initialize()
        self.project_directory = ProjectDirectory(path=self.run_root)
        fixture = (
            Path(__file__).resolve().parents[5]
            / "testSupport/flow-engine/rules/lsp/fixtures/fixture-3.swift"
        )
        local_fixture = self.run_root / "Fixture.swift"
        local_fixture.write_text(fixture.read_text(encoding="utf-8"), encoding="utf-8")
        prepared = (
            PrepareSearchTargetsOperationFactory()
            .make(self.project_directory)
            .execute(
                PrepareSearchTargetsInput(
                    source=FileAnalysisSource(path=local_fixture),
                    granularity=SearchTargetGranularity.UNIT,
                )
            )
        )
        target = next(
            candidate
            for candidate in prepared.targets
            if candidate.name == "NonEmptyRequestProcessor"
        )
        self.params = {
            "review_unit": NormalizedReviewUnit(
                target=target,
                applicability=RuleApplicabilityContext(
                    file_extension=".swift",
                    unit_kind="class",
                    tags=[],
                ),
                tag_evidence=[],
            ).model_dump(mode="json"),
            "source_context": SourceSearchContext(
                sources=[prepared.snapshot]
            ).model_dump(mode="json"),
        }
        self.sut = FlowRunOrchestratorFactory(
            base_dir_resolver=RunsBaseDirResolver(project_dir_fn=lambda: self.run_root),
            plugin_root=_PROJECT_ROOT,
            project_directory=self.project_directory,
            session_reader=StaticSessionIdReader("spec-057-lsp-repository"),
            operation_registrations=SourceOperationRegistrationsFactory(
                project_directory=self.project_directory,
            ).make(),
        ).build()

    def test_counts_classified_relationship_violations_without_model_arithmetic(
        self,
    ) -> None:
        started = self.sut.flow_start("lsp", self.params)
        analysis = started.steps[0]
        selection = self.sut.flow_next(
            {
                analysis.instance_id: {
                    "has_inheritance": True,
                    "relationship_terms": ["RequestProcessor"],
                    "contract_implementations": [],
                }
            }
        )
        self.assertEqual(
            [step.step_id for step in selection.steps],
            ["select_relationship_candidates"],
        )
        self.assertIn(
            "Reviewed subtype: NonEmptyRequestProcessor", selection.steps[0].prompt
        )
        candidate_ids = self._presented_candidate_ids(started.run_id)
        self.assertIn(f"candidate_id: {candidate_ids[0]}", selection.steps[0].prompt)
        inspections = self.sut.flow_next(
            {
                selection.steps[0].instance_id: {
                    "dispositions": [
                        {
                            "candidate_id": candidate_id,
                            "disposition": "INSPECT",
                            "reasoning": "The candidate may be the concrete base.",
                            "evidence": "Its declaration name matches the base type.",
                        }
                        for candidate_id in candidate_ids
                    ]
                }
            }
        )
        self.assertEqual(len(inspections.steps), 1)
        selected = self._selected_candidates(started.run_id)
        classifications = self.sut.flow_next(
            {
                inspections.steps[0].instance_id: {
                    "reasoning": "Read the selected base declaration.",
                    "evidence": f"Read {selected[0].source.path}.",
                }
            }
        )
        self.assertEqual(
            [step.step_id for step in classifications.steps],
            ["classify_relationship_violations"],
        )
        self.assertIn(
            "Reviewed subtype: NonEmptyRequestProcessor",
            classifications.steps[0].prompt,
        )
        exception = self.sut.flow_next(
            {
                classifications.steps[0].instance_id: {
                    "observations": [
                        {
                            "candidate_id": selected[0].candidate_id,
                            "classification": "NEW_GUARD",
                            "member": "process",
                            "is_exception": False,
                            "reasoning": "The completed comparison found a stronger precondition.",
                            "evidence": "NonEmptyRequestProcessor adds !request.isEmpty.",
                        }
                    ]
                }
            }
        )

        self.assertEqual(
            [step.step_id for step in exception.steps],
            ["classify_exception"],
        )
        self.assertIn(
            "Reviewed unit: NonEmptyRequestProcessor", exception.steps[0].prompt
        )
        reader = RulePromptSchemaReader()
        selection_instructions, dispositions = reader.read(selection.steps[0].prompt)
        inspection_instructions, inspection = reader.read(inspections.steps[0].prompt)
        comparison_instructions, observations = reader.read(
            classifications.steps[0].prompt
        )
        self.assertIn("every repository candidate", dispositions["dispositions"])
        self.assertIn("exactly", dispositions["dispositions.candidate_id"])
        self.assertIn("INSPECT", dispositions["dispositions.disposition"])
        self.assertIn("REJECT", dispositions["dispositions.disposition"])
        self.assertIn("metadata", dispositions["dispositions.reasoning"])
        self.assertIn("frontmatter", dispositions["dispositions.evidence"])
        self.assertIn("Do not read source", selection_instructions)
        self.assertNotIn("Use INSPECT", selection_instructions)

        self.assertIn("cannot be read", inspection["reasoning"])
        self.assertIn("path", inspection["evidence"])
        self.assertIn("declaration", inspection["evidence"])
        self.assertIn("Do not classify violations here", inspection_instructions)

        self.assertIn("independently evidenced violation", observations["observations"])
        self.assertIn("empty array", observations["observations"])
        self.assertIn("supporting candidate", observations["observations.candidate_id"])
        self.assertIn("override", observations["observations.member"])
        self.assertIn("this observation", observations["observations.is_exception"])
        self.assertIn("base contract", observations["observations.reasoning"])
        self.assertIn("source evidence", observations["observations.evidence"])
        for classification in (
            "NEW_GUARD",
            "WEAKENED_POSTCONDITION",
            "INVARIANT_VIOLATION",
        ):
            with self.subTest(classification=classification):
                self.assertIn(
                    classification, observations["observations.classification"]
                )
                self.assertNotIn(classification, comparison_instructions)
        self.assertIn("unable to verify", comparison_instructions)
        self.assertIn("same or weaker preconditions", comparison_instructions)
        self.assertFalse(
            any(
                event.get("step_id") == "contract_violations"
                and event.get("event") == "step_completed"
                for event in self._events(started.run_id)
            )
        )
        finished = self.sut.flow_next(
            {
                exception.steps[0].instance_id: {
                    "is_exception": False,
                    "additional_info": {
                        "reasoning": "The processor is not a NoOp.",
                        "evidence": "process adds a guard before forwarding the request.",
                    },
                }
            }
        )
        self.assertEqual(finished.status, "done", finished.error)
        metric = next(
            event
            for event in self._events(started.run_id)
            if event.get("event") == "step_completed"
            and event.get("step_id") == "contract_violations"
        )
        self.assertEqual(metric["outputs"]["value"], 1)
        self.assertIsNotNone(metric["metric_derivation"])
        completed = [
            event["step_id"]
            for event in self._events(started.run_id)
            if event.get("event") == "step_completed"
        ]
        self.assertEqual(completed.count("classify_relationship_violations"), 1)
        self.assertFalse(
            any(step.endswith(".classify_relationship") for step in completed)
        )

    def _presented_candidate_ids(self, run_id: str) -> list[str]:
        event = next(
            event
            for event in self._events(run_id)
            if event.get("event") == "step_completed"
            and event.get("step_id") == "search_relationship_candidates"
        )
        return [
            f"candidate-{index}"
            for index, _ in enumerate(event["outputs"]["candidates"], start=1)
        ]

    def _selected_candidates(self, run_id: str) -> list[SelectedSourceCandidate]:
        event = next(
            event
            for event in self._events(run_id)
            if event.get("event") == "step_completed"
            and event.get("step_id") == "validate_relationship_candidates"
        )
        return [
            SelectedSourceCandidate.model_validate(candidate)
            for candidate in event["outputs"]["selected_candidates"]
        ]

    def _events(self, run_id: str) -> list[dict[str, object]]:
        return [
            json.loads(line)
            for line in (self.run_root / "runs" / run_id / "events.jsonl")
            .read_text(encoding="utf-8")
            .splitlines()
            if line.strip()
        ]


if __name__ == "__main__":
    unittest.main()
