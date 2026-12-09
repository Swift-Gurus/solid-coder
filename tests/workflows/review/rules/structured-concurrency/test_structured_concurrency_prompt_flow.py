from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "mcp-server"))

from testSupport.workflows.review.rules.structured_concurrency.structured_concurrency_flow_case import (
    StructuredConcurrencyFlowCase,
)
from testSupport.workflows.review.validation.rule_prompt_schema_reader import (
    RulePromptSchemaReader,
)

"""
solid-name: TestStructuredConcurrencyPromptFlow
solid-category: integration-test
solid-spec: [SPEC-039, SPEC-055, SPEC-083]
solid-description: Verifies the independent fact classifiers, instructions, and evidence validation presented by the structured concurrency rule.
"""


class TestStructuredConcurrencyPromptFlow(StructuredConcurrencyFlowCase):
    __test__ = True

    def test_exposes_six_independent_fact_classifiers(self) -> None:
        started = self.harness.starter.start()

        self.assertEqual(
            [step.step_id for step in started.steps],
            [analysis.step_id for analysis in self.SCENARIO.analysis],
        )

    def test_uses_canonical_rule_detection_and_exception_instructions(self) -> None:
        checkpoint = self.harness.runner.complete()
        reader = RulePromptSchemaReader()
        reviewed_steps = {
            step_id: reader.read(prompt)
            for step_id, prompt in zip(
                checkpoint.step_ids, checkpoint.prompts, strict=True
            )
        }
        instructions = "\n".join(text for text, _ in reviewed_steps.values())

        for required in [
            "framework-managed cancellation",
            "does not inherit",
            "OSAllocatedUnfairLock<State>",
            "shared-state effects",
            "required\nordering",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, instructions)
        for step_id, field, required in (
            (
                "classify_concurrency_models",
                "models.legacy_bridge_only",
                "necessary legacy bridge",
            ),
            ("classify_concurrency_models", "verification.status", "UNABLE_TO_VERIFY"),
            (
                "classify_task_lifecycle",
                "tasks.is_test_code",
                "exempt from task lifecycle checks",
            ),
            (
                "classify_safety_bypasses",
                "bypasses.is_synchronization_primitive",
                "implements a synchronization primitive",
            ),
            (
                "classify_sequential_awaits",
                "awaits.requires_ordering",
                "synchronization and timing order",
            ),
            (
                "classify_bridges",
                "bridges.resumes_exactly_once",
                "every execution path",
            ),
            ("classify_bridges", "bridges.resumes_exactly_once", "exactly once"),
            (
                "classify_durations",
                "durations.uses_nanosecond_sleep",
                "Task.sleep(nanoseconds:)",
            ),
        ):
            with self.subTest(step=step_id, field=field, required=required):
                self.assertIn(required, reviewed_steps[step_id][1][field])
        self.assertNotIn("Count ", instructions)
        self.assertNotIn("Scoring:", instructions)
        self.assertNotIn("SEVERE", instructions)

    def test_rejects_missing_evidence_before_scoring(self) -> None:
        started = self.harness.starter.start()
        output = self.SCENARIO.analysis[0].output
        del output["models"][0]["evidence"]

        rejected = self.harness.orchestrator.flow_next(
            {started.steps[0].instance_id: output}
        )

        self.assertEqual(rejected.status, "ready")
        self.assertIn("evidence", rejected.steps[0].rejection_reason)
