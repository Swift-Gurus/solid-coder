"""Creates the exception resolver matching a rule's declared exception source."""

from harness.rule.fixed_rule_exception_resolver import FixedRuleExceptionResolver
from harness.rule.rule_exception_decision import RuleExceptionDecision
from harness.rule.rule_exception_declaration import RuleExceptionDeclaration
from harness.rule.rule_exception_resolver_making import RuleExceptionResolverMaking
from harness.rule.rule_exception_resolving import RuleExceptionResolving
from harness.rule.step_rule_exception_resolver import StepRuleExceptionResolver
from harness.rule.undeclared_rule_exception_resolver import (
    UndeclaredRuleExceptionResolver,
)
from harness.serialization.structured_model_decoding import StructuredModelDecoding
from harness.step.completed_step_outputs_resolving import CompletedStepOutputsResolving

"""
solid-name: RuleExceptionResolverFactory
solid-category: factory
solid-spec: [SPEC-083]
solid-description: Creates the step, fixed, or undeclared exception resolver selected by the kind of a rule's declared exception source, rejecting a source whose required payload is missing.
"""


class RuleExceptionResolverFactory(RuleExceptionResolverMaking):
    def __init__(
        self,
        outputs_resolver: CompletedStepOutputsResolving,
        exception_decoder: StructuredModelDecoding[RuleExceptionDecision],
    ) -> None:
        self._outputs_resolver = outputs_resolver
        self._exception_decoder = exception_decoder

    def make(self, declaration: RuleExceptionDeclaration) -> RuleExceptionResolving:
        if declaration.kind == "step":
            if declaration.step_id is None:
                raise ValueError("Exception source kind 'step' requires a step_id.")
            return StepRuleExceptionResolver(
                declaration.step_id, self._outputs_resolver, self._exception_decoder
            )
        if declaration.kind == "fixed":
            if declaration.fixed_decision is None:
                raise ValueError(
                    "Exception source kind 'fixed' requires a fixed_decision."
                )
            return FixedRuleExceptionResolver(declaration.fixed_decision)
        return UndeclaredRuleExceptionResolver()
