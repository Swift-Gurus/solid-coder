"""Defines derivation of a rule's exception declaration."""

from typing import Protocol

from harness.rule.rule_declaration import RuleDeclaration
from harness.rule.rule_exception_declaration import RuleExceptionDeclaration
from harness.step.step_def import StepDef

"""
solid-name: RuleExceptionDeclarationResolving
solid-category: abstraction
solid-spec: [SPEC-083]
solid-description: Contract for deriving whether a rule sources its exception from a step, a fixed decision, or nothing.
"""


class RuleExceptionDeclarationResolving(Protocol):
    def resolve(
        self,
        declaration: RuleDeclaration,
        steps: list[StepDef],
    ) -> RuleExceptionDeclaration: ...
