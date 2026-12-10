"""Creates the reader that rebinds delegated rule reports to their parent include."""

from harness.delegation.delegated_rule_result_reader import (
    DelegatedRuleResultReader,
    DelegatedRuleResultReading,
)
from harness.review.review_result_artifact_reader import ReviewResultArtifactReader
from harness.rule.rule_execution_instances_resolving import (
    RuleExecutionInstancesResolving,
)
from review.review_unit_source_identity_resolver import (
    ReviewUnitSourceIdentityResolving,
)

"""
solid-name: DelegatedRuleResultReaderFactory
solid-category: factory
solid-spec: [SPEC-083]
solid-description: Builds the delegated rule result reader that validates child review reports and rebinds them to the parent include's provenance and identity.
"""


class DelegatedRuleResultReaderFactory:
    def make(
        self,
        identities: ReviewUnitSourceIdentityResolving,
        instances: RuleExecutionInstancesResolving,
    ) -> DelegatedRuleResultReading:
        return DelegatedRuleResultReader(
            ReviewResultArtifactReader(), identities, instances
        )
