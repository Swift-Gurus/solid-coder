"""Composes deterministic executable-rule finalization dependencies."""

from harness.delegation.delegated_rule_result_reader import DelegatedRuleResultReader
from harness.flow.flow_validation_error_factory import FlowValidationErrorFactory
from harness.metric.metric_band_matcher import MetricBandMatcher
from harness.metric.metric_scoring_evaluator import MetricScoringEvaluator
from harness.metric.rule_metric_submission import RuleMetricSubmission
from harness.review.review_result_artifact_reader import ReviewResultArtifactReader
from harness.review.review_result_builder import ReviewResultBuilder
from harness.review.review_result_persister import ReviewResultPersister
from harness.review.review_run_finalizer import ReviewRunFinalizer
from harness.review.worst_review_severity_selector import WorstReviewSeveritySelector
from harness.rule.finalized_rule_result_publisher import FinalizedRuleResultPublisher
from harness.rule.rule_assessment_observations_decoder import (
    RuleAssessmentObservationsDecoder,
)
from harness.rule.rule_exception_decision import RuleExceptionDecision
from harness.rule.rule_exception_declaration_resolver import (
    RuleExceptionDeclarationResolver,
)
from harness.rule.rule_exception_resolver_factory import RuleExceptionResolverFactory
from harness.rule.rule_execution_completion_evaluator import (
    RuleExecutionCompletionEvaluator,
)
from harness.rule.rule_execution_instances_resolver import (
    RuleExecutionInstancesResolver,
)
from harness.rule.rule_observation_collector import RuleObservationCollector
from harness.rule.rule_result_event_publisher import RuleResultEventPublisher
from harness.rule.rule_review_result_builder import RuleReviewResultBuilder
from harness.rule.rule_review_result_persister import RuleReviewResultPersister
from harness.rule.rule_run_finalizer import RuleRunFinalizer
from harness.run.event_appender import EventAppending
from harness.run.run_completion_finalizing import RunCompletionFinalizing
from harness.serialization.pydantic_model_decoder import PydanticModelDecoder
from harness.step.completed_step_outputs_resolver import CompletedStepOutputsResolver
from review.normalized_review_unit import NormalizedReviewUnit
from review.review_unit_source_identity_resolver import ReviewUnitSourceIdentityResolver

"""
solid-name: RuleRunFinalizerFactory
solid-category: factory
solid-spec: [SPEC-039, SPEC-044, SPEC-083]
solid-description: Assembles rule-run completion so finished executable review rules are scored, persisted, and audited deterministically.
"""


class RuleRunFinalizerFactory:
    def build(
        self,
        event_appender: EventAppending,
    ) -> RunCompletionFinalizing:
        error_factory = FlowValidationErrorFactory()
        outputs_resolver = CompletedStepOutputsResolver(error_factory)
        severity_selector = WorstReviewSeveritySelector()
        publication = FinalizedRuleResultPublisher(
            RuleReviewResultPersister(), RuleResultEventPublisher(event_appender)
        )
        rule_finalizer = RuleRunFinalizer(
            observation_collector=RuleObservationCollector(
                outputs_resolver=outputs_resolver,
                assessment_decoder=RuleAssessmentObservationsDecoder(
                    metric_submission_decoder=PydanticModelDecoder(
                        model_type=RuleMetricSubmission,
                    ),
                    exception_decoder=PydanticModelDecoder(
                        model_type=RuleExceptionDecision,
                    ),
                ),
                declaration_resolver=RuleExceptionDeclarationResolver(),
                exception_resolvers=RuleExceptionResolverFactory(outputs_resolver),
            ),
            result_builder=RuleReviewResultBuilder(
                scorer=MetricScoringEvaluator(MetricBandMatcher()),
                severity_selector=severity_selector,
            ),
            publication=publication,
        )
        return ReviewRunFinalizer(
            instances_resolver=self._instances(),
            publication=publication,
            rule_finalizer=rule_finalizer,
            result_builder=ReviewResultBuilder(severity_selector),
            result_persister=ReviewResultPersister(),
        )

    def delegated_results(self) -> DelegatedRuleResultReader:
        return DelegatedRuleResultReader(
            ReviewResultArtifactReader(), self._identities(), self._instances()
        )

    def _identities(self) -> ReviewUnitSourceIdentityResolver:
        return ReviewUnitSourceIdentityResolver(
            PydanticModelDecoder(NormalizedReviewUnit)
        )

    def _instances(self) -> RuleExecutionInstancesResolver:
        return RuleExecutionInstancesResolver(
            RuleExecutionCompletionEvaluator(RuleExceptionDeclarationResolver()),
            self._identities(),
        )
