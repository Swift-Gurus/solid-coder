"""Resolves the absence of a rule exception."""

from harness.rule.rule_exception_outcome import RuleExceptionOutcome
from harness.rule.rule_exception_resolving import RuleExceptionResolving
from harness.run.run_state import RunState

"""
solid-name: UndeclaredRuleExceptionResolver
solid-category: service
solid-spec: [SPEC-083]
solid-description: Resolves a rule without any exception source as not excepted and without a recorded decision.
"""


class UndeclaredRuleExceptionResolver(RuleExceptionResolving):
    def resolve(self, run_state: RunState) -> RuleExceptionOutcome:
        return RuleExceptionOutcome()
