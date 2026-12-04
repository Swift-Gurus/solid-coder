from source.analysis.matching.source_owned_members_resolver import (
    SourceOwnedMembersResolver,
)
from source.analysis.matching.source_related_members_resolver import (
    SourceRelatedMembersResolver,
)
from source.analysis.matching.source_requirement_matcher_factory import (
    SourceRequirementMatcherFactory,
)
from source.analysis.matching.swift_synthesized_contract_members_resolver import (
    SwiftSynthesizedContractMembersResolver,
)
from source.analysis.matching.swift_synthesized_witness_matcher import (
    SwiftSynthesizedWitnessMatcher,
)
from source.analysis.operations.source_contract_members_operation import (
    SourceContractMembersOperation,
)
from source.analysis.relationships.source_contract_owners_resolver import (
    SourceContractOwnersResolver,
)

"""
solid-name: SourceContractMembersOperationFactory
solid-category: factory
solid-spec: [SPEC-067]
solid-description: Composes project contract matching and Swift standard-library witness matching for source review.
"""


class SourceContractMembersOperationFactory:
    def make(self) -> SourceContractMembersOperation:
        return SourceContractMembersOperation(
            requirements=SourceRequirementMatcherFactory().make(),
            synthesized_contracts=SwiftSynthesizedContractMembersResolver(
                members=SourceRelatedMembersResolver(SourceOwnedMembersResolver()),
                matcher=SwiftSynthesizedWitnessMatcher(),
            ),
            contract_owners=SourceContractOwnersResolver(),
        )
