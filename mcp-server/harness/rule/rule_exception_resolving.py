"""Defines resolution of a rule's exception outcome from its run state."""

from typing import Protocol

from harness.rule.rule_exception_outcome import RuleExceptionOutcome
from harness.run.run_state import RunState

"""
solid-name: RuleExceptionResolving
solid-category: abstraction
solid-spec: [SPEC-083]
solid-description: Contract for resolving the exception outcome of one completed rule run.
"""


class RuleExceptionResolving(Protocol):
    def resolve(self, run_state: RunState) -> RuleExceptionOutcome: ...
