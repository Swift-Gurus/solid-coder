"""Creates the resolver of completed review-rule executions."""

from harness.rule.rule_exception_declaration_resolver import (
    RuleExceptionDeclarationResolver,
)
from harness.rule.rule_execution_completion_evaluator import (
    RuleExecutionCompletionEvaluator,
)
from harness.rule.rule_execution_instances_resolver import (
    RuleExecutionInstancesResolver,
)
from harness.rule.rule_execution_instances_resolving import (
    RuleExecutionInstancesResolving,
)
from review.review_unit_source_identity_resolver import (
    ReviewUnitSourceIdentityResolving,
)

"""
solid-name: RuleExecutionInstancesResolverFactory
solid-category: factory
solid-spec: [SPEC-083]
solid-description: Builds the resolver that identifies completed root and included review-rule executions eligible for finalization, attributing each to its review-unit source identity.
"""


class RuleExecutionInstancesResolverFactory:
    def make(
        self, identities: ReviewUnitSourceIdentityResolving
    ) -> RuleExecutionInstancesResolving:
        return RuleExecutionInstancesResolver(
            RuleExecutionCompletionEvaluator(RuleExceptionDeclarationResolver()),
            identities,
        )
