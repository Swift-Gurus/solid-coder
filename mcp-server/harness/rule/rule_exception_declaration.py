"""Defines where a rule workflow sources its exception decision."""

from typing import Literal

from harness.rule.rule_exception_decision import RuleExceptionDecision
from pydantic import BaseModel, ConfigDict

"""
solid-name: RuleExceptionDeclaration
solid-category: model
solid-spec: [SPEC-083]
solid-description: Declares whether a rule exception comes from a model-classified step, a fixed authored decision, or is absent.
"""


class RuleExceptionDeclaration(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    kind: Literal["step", "fixed", "none"] = "none"
    step_id: str | None = None
    fixed_decision: RuleExceptionDecision | None = None
