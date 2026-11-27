"""Exercises candidate binding through loaded aggregate workflows."""

import tempfile
import unittest
from pathlib import Path

import yaml
from harness.flow.flow_submission_format import FlowSubmissionFormat
from harness.run.flow_run_orchestrator_factory import FlowRunOrchestratorFactory
from harness.run.runs_base_dir_resolver import RunsBaseDirResolver
from pipeline.flow_result_renderer_creator import FlowResultRendererCreator

"""
solid-name: TestCandidatePromptPreservation
solid-category: unit-test
solid-description: Verifies candidates retain their review context in nested and flat aggregate instructions.
"""


class TestCandidatePromptPreservation(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.fixture = (
            Path(__file__).resolve().parents[4]
            / "testSupport/mcp-server/harness/aggregate/fixtures/fixture-1"
        )
        self.parameters = yaml.safe_load((self.fixture / "parameters.yaml").read_text())
        self.runs = {
            mode: FlowRunOrchestratorFactory(
                base_dir_resolver=RunsBaseDirResolver(
                    project_dir_fn=lambda mode=mode: self.root / mode.value
                ),
                plugin_root=self.fixture,
                submission_format=mode,
            ).build()
            for mode in FlowSubmissionFormat
        }
        self.renderer = FlowResultRendererCreator().create()

    def test_each_candidate_retains_its_path_unit_and_review_target(self) -> None:
        for mode, run in self.runs.items():
            with self.subTest(mode=mode.value):
                started = run.flow_start(
                    str(self.fixture / "workflow.yaml"), self.parameters
                )
                self.assertIsNone(started.error, started.error)
                inventory = {"candidates": self.parameters["candidates"]}
                if mode == FlowSubmissionFormat.FLAT_ARRAY:
                    outputs = {
                        "submissions": [
                            {"id": started.steps[0].submission_id, "result": inventory}
                        ]
                    }
                else:
                    outputs = {started.steps[0].instance_id: inventory}
                candidates = run.flow_next(outputs)
                self.assertIsNone(candidates.error, candidates.error)
                self.assertEqual(len(candidates.steps), 4)
                rendered = self.renderer.render_next(candidates)
                for candidate in self.parameters["candidates"]:
                    with self.subTest(candidate=candidate["id"]):
                        for field in ("path", "unit", "target"):
                            self.assertIn(candidate[field], rendered)
                for number, step in enumerate(candidates.steps, start=1):
                    if mode == FlowSubmissionFormat.NESTED:
                        self.assertIn(
                            f"{step.authored_step.prompt}\nApplicable assignments:\n"
                            f"Item: {step.batch.label}\n"
                            f"Workflow alias: {step.batch.workflow_alias}\n"
                            f"Step: {step.authored_step.step_id}",
                            rendered,
                        )
                    else:
                        self.assertIn(
                            f"Instruction {number}: {step.authored_step.workflow_id} / "
                            f"{step.authored_step.step_id}\n{step.authored_step.prompt}\nResult schema:",
                            rendered,
                        )
                        self.assertIn(
                            f"{step.submission_id}: target {step.batch.label}; instruction {number}",
                            rendered,
                        )
