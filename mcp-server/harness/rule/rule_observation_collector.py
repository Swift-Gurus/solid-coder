"""Collects typed observations from completed executable rule steps."""

from findings.metric_additional_info import MetricAdditionalInfo
from harness.metric.rule_metric_observation import RuleMetricObservation
from harness.metric.unavailable_rule_metric import UnavailableRuleMetric
from harness.rule.rule_assessment_observations_decoding import (
    RuleAssessmentObservationsDecoding,
)
from harness.rule.rule_exception_declaration_resolving import (
    RuleExceptionDeclarationResolving,
)
from harness.rule.rule_exception_resolver_making import RuleExceptionResolverMaking
from harness.rule.rule_execution_instance import RuleExecutionInstance
from harness.rule.rule_observation_collecting import RuleObservationCollecting
from harness.rule.rule_observations import RuleObservations
from harness.run.run_state import RunState
from harness.step.completed_step_outputs_resolving import CompletedStepOutputsResolving

"""
solid-name: RuleObservationCollector
solid-category: service
solid-spec: [SPEC-039, SPEC-066, SPEC-083]
solid-description: Collects validated metric observations, unavailable metrics, and the optional exception decision for one executable review rule. The exception is model-classified by a step, authored as a fixed decision, or absent and treated as not excepted.
"""


class RuleObservationCollector(RuleObservationCollecting):
    def __init__(
        self,
        outputs_resolver: CompletedStepOutputsResolving,
        assessment_decoder: RuleAssessmentObservationsDecoding,
        declaration_resolver: RuleExceptionDeclarationResolving,
        exception_resolvers: RuleExceptionResolverMaking,
    ) -> None:
        self._outputs_resolver = outputs_resolver
        self._assessment_decoder = assessment_decoder
        self._declaration_resolver = declaration_resolver
        self._exception_resolvers = exception_resolvers

    def collect(
        self,
        instance: RuleExecutionInstance,
        run_state: RunState,
    ) -> RuleObservations:
        assessment_step = next(
            (step for step in instance.steps if step.assessment is not None),
            None,
        )
        if assessment_step is not None and assessment_step.assessment is not None:
            return self._assessment_decoder.decode(
                assessment_step.assessment,
                self._outputs_resolver.resolve(assessment_step.id, run_state),
            )

        metrics: list[RuleMetricObservation] = []
        unavailable_metrics: list[UnavailableRuleMetric] = []

        for step in instance.steps:
            if step.metric is not None:
                skipped = run_state.skipped.get(step.id)
                if skipped is not None:
                    if step.metric.unavailable_reason is not None:
                        unavailable_metrics.append(
                            UnavailableRuleMetric(
                                metric_id=step.metric.metric_id,
                                observation_id=step.metric.observation_id,
                                additional_info=MetricAdditionalInfo(
                                    reasoning=step.metric.unavailable_reason,
                                    evidence=skipped.evidence.model_dump_json(),
                                ),
                            )
                        )
                    continue
                outputs = self._outputs_resolver.resolve(step.id, run_state)
                metrics.append(
                    RuleMetricObservation(
                        declaration=step.metric,
                        value=outputs.get("value"),
                        additional_info=outputs.get("additional_info"),
                        derivation=run_state.metric_derivations.get(step.id),
                    )
                )

        exception_declaration = self._declaration_resolver.resolve(
            instance.workflow.declaration, instance.steps
        )
        return RuleObservations(
            metrics=metrics,
            unavailable_metrics=unavailable_metrics,
            exception=self._exception_resolvers.make(exception_declaration).resolve(
                run_state
            ),
        )
