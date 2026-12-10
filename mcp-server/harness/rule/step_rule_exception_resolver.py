"""Resolves a rule exception from a completed model-classified exception step."""

from harness.rule.rule_exception_decision import RuleExceptionDecision
from harness.rule.rule_exception_outcome import RuleExceptionOutcome
from harness.rule.rule_exception_resolving import RuleExceptionResolving
from harness.run.run_state import RunState
from harness.serialization.structured_model_decoding import StructuredModelDecoding
from harness.step.completed_step_outputs_resolving import CompletedStepOutputsResolving

"""
solid-name: StepRuleExceptionResolver
solid-category: service
solid-spec: [SPEC-083]
solid-description: Resolves a rule exception outcome from the validated output of a completed model-classified exception step.
"""


class StepRuleExceptionResolver(RuleExceptionResolving):
    def __init__(
        self,
        step_id: str,
        outputs_resolver: CompletedStepOutputsResolving,
        exception_decoder: StructuredModelDecoding[RuleExceptionDecision],
    ) -> None:
        self._step_id = step_id
        self._outputs_resolver = outputs_resolver
        self._exception_decoder = exception_decoder

    def resolve(self, run_state: RunState) -> RuleExceptionOutcome:
        outputs = self._outputs_resolver.resolve(self._step_id, run_state)
        return RuleExceptionOutcome(
            decision=self._exception_decoder.decode(
                {
                    "is_exception": outputs.get("is_exception"),
                    "additional_info": outputs.get("additional_info"),
                },
                f"exception step '{self._step_id}' output",
            )
        )
