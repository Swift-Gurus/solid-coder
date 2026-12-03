"""Provides the standard audited rule-step output declaration."""

from harness.output.output_spec import OutputSpec
from harness.rule.rule_additional_info_output_providing import (
    RuleAdditionalInfoOutputProviding,
)

"""
solid-name: RuleAdditionalInfoOutputProvider
solid-category: service
solid-spec: [SPEC-039]
solid-description: Supplies the required reasoning-and-evidence output contract shared by metric and exception steps.
"""


class RuleAdditionalInfoOutputProvider(RuleAdditionalInfoOutputProviding):
    def provide(self) -> OutputSpec:
        return OutputSpec(
            name="additional_info",
            type="data",
            schema={
                "type": "object",
                "description": "Reasoning and supporting evidence for the assessment.",
                "properties": {
                    "reasoning": {
                        "type": "string",
                        "minLength": 1,
                        "description": "Explain how the reviewed material supports the reported result.",
                    },
                    "evidence": {
                        "type": "string",
                        "minLength": 1,
                        "description": "Quote or identify evidence in the reviewed material that directly supports the reported result.",
                    },
                },
                "required": ["reasoning", "evidence"],
                "additionalProperties": False,
            },
        )
