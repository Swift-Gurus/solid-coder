"""Tests flow-based prospective source health checking."""

import unittest
from pathlib import Path
from unittest.mock import MagicMock

from _path_bootstrap import ensure_on_path

ensure_on_path(
    Path(__file__).resolve().parents[3] / "mcp-server",
    Path(__file__).resolve().parent,
)

from codex_flow_continuation_instruction_builder import (
    CodexFlowContinuationInstructionBuilder,
)
from flow_recovery_guidance import FlowRecoveryGuidance
from gate_flow_prompt_builder import GateFlowPromptBuilder
from harness.flow.flow_start_result import FlowStartResult
from harness.flow.flow_status_result import FlowStatusResult
from health_check_outcome import HealthCheckOutcome
from review.prepare_review_input import PrepareReviewInput
from source.analysis.operations.source_introduction_evidence import (
    SourceIntroductionEvidence,
)
from source.text_analysis_source import TextAnalysisSource
from workflow_health_checker import WorkflowHealthChecker

"""
solid-name: WorkflowHealthCheckerFixture
solid-category: unit-test
solid-description: Provides prospective review coordination scenarios.
"""


class WorkflowHealthCheckerFixture(unittest.TestCase):
    __test__ = False

    def setUp(self) -> None:
        self.flow = MagicMock()
        self.renderer = MagicMock()
        self.runner = MagicMock()
        self.runner_factory = MagicMock()
        self.runner_factory.make.return_value = self.runner
        self.result_reader = MagicMock()
        self.assessor = MagicMock()
        self.introductions = MagicMock()
        self.logger = MagicMock()
        self.proof = SourceIntroductionEvidence(
            reasoning="Compared source versions.", evidence="Source hashes."
        )
        self.introductions.execute.return_value = self.proof
        self.input_builder = MagicMock()
        self.continuation_builder = CodexFlowContinuationInstructionBuilder(
            recovery=FlowRecoveryGuidance()
        )
        self.prompt_builder = GateFlowPromptBuilder(
            continuation_instruction_builder=self.continuation_builder,
        )
        self.review_input = PrepareReviewInput(
            target=TextAnalysisSource(
                text="struct NewFeature {}",
                virtual_path="/project/Sources/NewFeature.swift",
            )
        )
        self.input_builder.build.return_value = self.review_input
        self.flow.flow_start.return_value = FlowStartResult(
            run_id="gate-run",
            steps=[],
            isolated=True,
        )
        self.renderer.render_start.return_value = "first ready review step"
        self.runner.run.return_value = "Flow complete."
        self.flow.flow_status.return_value = FlowStatusResult(
            flow="SOLID Gate on Write",
            run_id="gate-run",
            status="done",
            turn_count=3,
            max_turns=500,
            completed=["rule.metric"],
            running=[],
            pending=[],
        )
        self.review_result = MagicMock()
        self.result_reader.read.return_value = self.review_result
        self.outcome = HealthCheckOutcome(introduction_evidence=self.proof)
        self.assessor.assess.return_value = self.outcome
        self.sut = WorkflowHealthChecker(
            flow=self.flow,
            renderer=self.renderer,
            runner_factory=self.runner_factory,
            result_reader=self.result_reader,
            assessor=self.assessor,
            introductions=self.introductions,
            logger=self.logger,
            input_builder=self.input_builder,
            prompt_builder=self.prompt_builder,
            timeout_seconds=321,
        )
