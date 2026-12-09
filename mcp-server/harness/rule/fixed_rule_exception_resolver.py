"""Resolves a rule exception from a fixed authored decision."""

from harness.rule.rule_exception_decision import RuleExceptionDecision
from harness.rule.rule_exception_outcome import RuleExceptionOutcome
from harness.rule.rule_exception_resolving import RuleExceptionResolving
from harness.run.run_state import RunState

"""
solid-name: FixedRuleExceptionResolver
solid-category: service
solid-spec: [SPEC-083]
solid-description: Resolves a rule exception outcome from the fixed decision authored in the rule declaration.
"""


class FixedRuleExceptionResolver(RuleExceptionResolving):
    def __init__(self, decision: RuleExceptionDecision) -> None:
        self._decision = decision

    def resolve(self, run_state: RunState) -> RuleExceptionOutcome:
        return RuleExceptionOutcome(decision=self._decision)
