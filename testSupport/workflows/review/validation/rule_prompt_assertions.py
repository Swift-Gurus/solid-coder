"""Asserts which steps and instructions a rule workflow presents to the model."""

import unittest

from testSupport.workflows.review.validation.rule_instruction_block_reader import (
    RuleInstructionBlockReader,
)
from testSupport.workflows.review.validation.rule_validation_scenario import (
    RuleValidationScenario,
)
from testSupport.workflows.review.validation.rule_workflow_checkpoint import (
    RuleWorkflowCheckpoint,
)

"""
solid-name: RulePromptAssertions
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Asserts that a rule workflow exposes only its model-owned steps and presents the canonical detection and exception instructions without echoing the reviewed source.
"""


class RulePromptAssertions:
    def __init__(
        self,
        case: unittest.TestCase,
        scenario: RuleValidationScenario,
        reader: RuleInstructionBlockReader,
    ) -> None:
        self._case = case
        self._scenario = scenario
        self._reader = reader

    def assert_exposed_steps(
        self,
        checkpoint: RuleWorkflowCheckpoint,
        review_unit: str,
        review_unit_name: str,
    ) -> None:
        self._case.assertEqual(
            set(checkpoint.step_ids),
            {
                *(analysis.step_id for analysis in self._scenario.analysis),
                *(
                    metric.step_id
                    for metric in self._scenario.metrics
                    if not metric.mcp_owned
                ),
                *(["classify_exception"] if self._scenario.has_exception_step else []),
                *self._scenario.extra_model_steps,
            },
        )
        self._case.assertNotIn("score_results", checkpoint.step_ids)
        prompts = "\n".join(checkpoint.prompts)
        self._case.assertNotIn(review_unit, prompts)
        self._case.assertIn(review_unit_name, prompts)

    def assert_canonical_instructions(self, checkpoint: RuleWorkflowCheckpoint) -> None:
        rule = self._scenario.rule_path.read_text(encoding="utf-8")
        for metric in self._scenario.metrics:
            definition = self._reader.definition(
                rule, metric.detection_id, metric.detection_name
            )
            detection = self._reader.detection(
                rule, metric.detection_id, metric.detection_name
            )
            if definition is not None:
                self._case.assertTrue(
                    any(definition in prompt for prompt in checkpoint.prompts),
                    f"Missing {metric.detection_id} definition",
                )
            self._case.assertTrue(
                any(detection in prompt for prompt in checkpoint.prompts),
                f"Missing {metric.detection_id} instructions",
            )
        if self._scenario.has_authored_exceptions:
            self._case.assertTrue(
                any(
                    self._reader.exceptions(rule) in prompt
                    for prompt in checkpoint.prompts
                )
            )
        elif self._scenario.has_exception_step:
            self._case.assertTrue(
                any(
                    "no rule-wide exception" in prompt.lower()
                    for prompt in checkpoint.prompts
                )
            )
