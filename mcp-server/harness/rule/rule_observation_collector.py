"""Collects typed observations from completed executable rule steps."""

from findings.metric_additional_info import MetricAdditionalInfo
from harness.flow.flow_validation_error_creating import FlowValidationErrorCreating
from harness.metric.rule_metric_observation import RuleMetricObservation
from harness.metric.unavailable_rule_metric import UnavailableRuleMetric
from harness.rule.rule_assessment_observations_decoding import (
    RuleAssessmentObservationsDecoding,
)
from harness.rule.rule_exception_decision import RuleExceptionDecision
from harness.rule.rule_execution_instance import RuleExecutionInstance
from harness.rule.rule_observation_collecting import RuleObservationCollecting
from harness.rule.rule_observations import RuleObservations
from harness.run.run_state import RunState
from harness.step.completed_step_outputs_resolving import CompletedStepOutputsResolving

"""
solid-name: RuleObservationCollector
solid-category: service
solid-spec: [SPEC-039, SPEC-066]
solid-description: Collects validated observations and authored or model-classified exception decisions for one executable review rule.
"""


class RuleObservationCollector(RuleObservationCollecting):
    def __init__(
        self,
        outputs_resolver: CompletedStepOutputsResolving,
        assessment_decoder: RuleAssessmentObservationsDecoding,
        error_factory: FlowValidationErrorCreating,
    ) -> None:
        self._outputs_resolver = outputs_resolver
        self._assessment_decoder = assessment_decoder
        self._error_factory = error_factory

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
        exception = instance.workflow.declaration.exception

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
            elif step.type == "exception":
                outputs = self._outputs_resolver.resolve(step.id, run_state)
                exception = RuleExceptionDecision.model_validate(
                    {
                        "is_exception": outputs.get("is_exception"),
                        "additional_info": outputs.get("additional_info"),
                    }
                )

        if exception is None:
            raise self._error_factory.create(
                f"Rule workflow '{instance.workflow.workflow_id}' has no completed exception observation"
            )
        return RuleObservations(
            metrics=metrics,
            unavailable_metrics=unavailable_metrics,
            exception=exception,
        )
