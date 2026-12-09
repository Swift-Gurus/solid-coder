"""Defines whether one rule result is excepted and which decision supports it."""

from harness.rule.rule_exception_decision import RuleExceptionDecision
from pydantic import BaseModel, ConfigDict

"""
solid-name: RuleExceptionOutcome
solid-category: model
solid-spec: [SPEC-083]
solid-description: Represents whether a rule evaluation is excepted, carrying the audited exception decision only when the rule declares one.
"""


class RuleExceptionOutcome(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    decision: RuleExceptionDecision | None = None

    @property
    def is_excepted(self) -> bool:
        return self.decision is not None and self.decision.is_exception
