"""Derives a rule's exception declaration from its declaration and steps."""

from harness.rule.rule_declaration import RuleDeclaration
from harness.rule.rule_exception_declaration import RuleExceptionDeclaration
from harness.rule.rule_exception_declaration_resolving import (
    RuleExceptionDeclarationResolving,
)
from harness.step.step_def import StepDef

"""
solid-name: RuleExceptionDeclarationResolver
solid-category: service
solid-spec: [SPEC-083]
solid-description: Derives whether a rule sources its exception from a classification step, a fixed authored decision, or neither.
"""


class RuleExceptionDeclarationResolver(RuleExceptionDeclarationResolving):
    def resolve(
        self,
        declaration: RuleDeclaration,
        steps: list[StepDef],
    ) -> RuleExceptionDeclaration:
        exception_step = next(
            (step for step in steps if step.type == "exception"), None
        )
        if exception_step is not None:
            return RuleExceptionDeclaration(kind="step", step_id=exception_step.id)
        if declaration.exception is not None:
            return RuleExceptionDeclaration(
                kind="fixed", fixed_decision=declaration.exception
            )
        return RuleExceptionDeclaration(kind="none")
