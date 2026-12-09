from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "mcp-server"))

from harness.run.event_replayer import EventParser

from testSupport.harness.workflow.event_reader import FlowRunEventReader
from testSupport.workflows.review.rules.lsp.lsp_contract_analysis_outputs import (
    LspContractAnalysisOutputs,
)
from testSupport.workflows.review.rules.lsp.lsp_contract_members_reader import (
    LspContractMembersReader,
)
from testSupport.workflows.review.rules.lsp.lsp_flow_case import LspFlowCase
from testSupport.workflows.review.validation.rule_prompt_schema_reader import (
    RulePromptSchemaReader,
)

"""
solid-name: TestLSPPromptFlow
solid-category: integration-test
solid-spec: [SPEC-039, SPEC-055, SPEC-057, SPEC-083]
solid-description: Verifies the instructions presented to the model by the Liskov substitution rule and that a false inheritance trigger skips repository relationship work.
"""


class TestLSPPromptFlow(LspFlowCase):
    __test__ = True

    def test_uses_canonical_rule_detection_and_exception_instructions(self) -> None:
        checkpoint = self.harness.runner.complete()
        prompts = dict(zip(checkpoint.step_ids, checkpoint.prompts, strict=True))
        reader = RulePromptSchemaReader()
        contract_instructions, contract = reader.read(
            prompts["analyze_substitutability"]
        )
        noop_instructions, noop = reader.read(prompts["classify_exception"])

        self.assertIn("concrete base class", contract["has_inheritance"])
        self.assertIn("declares an override", contract["has_inheritance"])
        self.assertIn(
            "supplied unit name as the sole term", contract["relationship_terms"]
        )
        self.assertIn("each listed member ID", contract["contract_implementations"])
        self.assertIn("Copy", contract["contract_implementations.member"])
        classification = contract["contract_implementations.classification"]
        for term in (
            "MEANINGFUL",
            "EMPTY",
            "FATAL",
            "preconditionFailure",
            "assertionFailure",
            "fatalError",
        ):
            with self.subTest(term=term):
                self.assertIn(term, classification)
        self.assertIn("call path", contract["contract_implementations.evidence"])
        self.assertIn("Consider helper behavior", contract_instructions)
        self.assertIn("comments", contract_instructions.lower())
        self.assertNotIn("`contract_implementations`", contract_instructions)
        self.assertIn("NoOp", noop["is_exception"])
        self.assertIn("reasoning and evidence", noop["additional_info"])
        self.assertIn("contract members", noop["additional_info.reasoning"])
        self.assertIn("completed analyses", noop["additional_info.evidence"])
        self.assertIn("name", noop_instructions)
        self.assertIn("all contract members", noop_instructions)
        self.assertIn("Actual fatalError calls", noop_instructions)

        unavailable = self.harness.results.rule_result(
            checkpoint.run_id
        ).unavailable_metrics
        self.assertEqual(
            {(item.metric_id, item.observation_id) for item in unavailable},
            {("LSP-3", "value"), ("LSP-4", "value")},
        )
        self.assertTrue(
            all("isPlaying" in item.additional_info.evidence for item in unavailable)
        )

    def test_false_inheritance_trigger_skips_repository_relationship_work(self) -> None:
        started = self.harness.starter.start()

        self.assertEqual(
            [step.step_id for step in started.steps],
            ["analyze_substitutability"],
        )
        self.assertIn(
            "Protocol requirements declared without bodies are not implementations",
            started.steps[0].prompt,
        )
        self.assertIn(
            "Distinguish class inheritance from protocol conformance",
            started.steps[0].prompt,
        )
        analysis = LspContractAnalysisOutputs(
            LspContractMembersReader(self.harness.project_root),
            self.harness.fixture.name,
        )
        measured = self.harness.orchestrator.flow_next(
            {started.steps[0].instance_id: analysis.output(started.run_id)}
        )

        self.assertEqual(
            [step.step_id for step in measured.steps], ["classify_exception"]
        )
        self.assertTrue(
            all(
                "LSP_SHARED_ANALYSIS_EVIDENCE" not in step.prompt
                for step in measured.steps
            )
        )
        events = FlowRunEventReader(EventParser()).read(
            self.harness.project_root / "runs" / started.run_id / "events.jsonl"
        )
        skipped = {
            event["step_id"] for event in events if event.get("event") == "step_skipped"
        }
        self.assertTrue(
            {
                "prepare_relationship_query",
                "search_relationship_candidates",
                "present_relationship_candidates",
                "select_relationship_candidates",
                "validate_relationship_candidates",
                "classify_relationship_violations",
            }.issubset(skipped),
            skipped,
        )
