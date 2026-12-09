from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "mcp-server"))

from testSupport.workflows.review.rules.swiftui.swiftui_flow_case import (
    SwiftUIFlowCase,
)
from testSupport.workflows.review.validation.rule_prompt_schema_reader import (
    RulePromptSchemaReader,
)

"""
solid-name: TestSwiftUIPromptFlow
solid-category: integration-test
solid-spec: [SPEC-039, SPEC-055, SPEC-057, SPEC-083]
solid-description: Verifies the instructions presented to the model by the SwiftUI rule, observation-level exceptions, and evidence validation.
"""


class TestSwiftUIPromptFlow(SwiftUIFlowCase):
    __test__ = True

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
            "builder-only",
            "expression occurrences",
            "named subview",
            "No demonstrated reuse",
            "including `body`",
            "Button actions",
            "Task lifecycle",
            "only the relevant observation",
            "reviewed view only",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, instructions)

        _, purity = reviewed_steps["classify_view_purity"]
        self.assertIn("Innermost owning", purity["behaviors.location"])
        self.assertIn("ACTION_FORWARDING", purity["behaviors.classification"])
        self.assertIn("SwiftUI-native", purity["behaviors.classification"])
        self.assertIn("complete inventory", purity["limitations"])
        _, countable = reviewed_steps["classify_countable_observations"]
        self.assertIn("preview-only code", countable["preview_facts.is_preview"])
        self.assertIn("preview instantiation", countable["preview_facts.has_preview"])

    def test_observation_exception_excludes_only_matching_metric(self) -> None:
        started = self.harness.starter.start()
        observations = [
            {
                **observation,
                "is_exception": observation["classification"] == "FIXED_FRAME",
            }
            for observation in self.SCENARIO.analysis[0].output["observations"]
        ]

        countable = next(
            step
            for step in started.steps
            if step.step_id == "classify_countable_observations"
        )
        extrema = next(
            step
            for step in started.steps
            if step.step_id == "classify_extrema_observations"
        )
        ready = self.harness.orchestrator.flow_next(
            {
                countable.instance_id: {
                    **self.SCENARIO.analysis[0].output,
                    "observations": observations,
                },
                extrema.instance_id: self.SCENARIO.analysis[1].output,
                next(
                    step.instance_id
                    for step in started.steps
                    if step.step_id == "classify_view_purity"
                ): self.SCENARIO.analysis[2].output,
            }
        )
        completed = self.harness.runner.finish(ready, started.run_id)

        self.assertEqual(completed.result.status, "done", completed.result.error)
        result = self.harness.results.rule_result(started.run_id)
        metrics = {
            (metric.metric_id, metric.observation_id): metric
            for metric in result.metrics
        }
        fixed_frame = metrics[("SUI-9", "value")]
        self.assertEqual(fixed_frame.value, 0)
        self.assertEqual(fixed_frame.severity, "COMPLIANT")
        self.assertEqual(metrics[("SUI-8", "value")].value, 1)
        self.assertEqual(result.severity, "SEVERE")

    def test_rejects_an_observation_without_required_evidence(self) -> None:
        started = self.harness.starter.start()
        invalid = dict(self.SCENARIO.analysis[0].output["observations"][0])
        invalid.pop("evidence")

        classifier = next(
            step
            for step in started.steps
            if step.step_id == "classify_countable_observations"
        )
        rejected = self.harness.orchestrator.flow_next(
            {
                classifier.instance_id: {
                    **self.SCENARIO.analysis[0].output,
                    "observations": [invalid],
                },
            }
        )

        self.assertEqual(rejected.status, "ready")
        step_ids = {step.step_id for step in rejected.steps}
        self.assertIn("classify_countable_observations", step_ids)
        self.assertTrue(
            {
                "preview_only_count",
                "views_without_preview_count",
                "bad_accessibility_count",
                "fixed_frame_count",
                "over_isolated_count",
            }.isdisjoint(step_ids)
        )
        classifier = next(
            step
            for step in rejected.steps
            if step.step_id == "classify_countable_observations"
        )
        self.assertIn("evidence", classifier.rejection_reason)
