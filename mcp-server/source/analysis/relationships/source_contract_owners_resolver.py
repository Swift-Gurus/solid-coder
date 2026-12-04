from source.analysis.relationships.source_relationship_inventory import (
    SourceRelationshipInventory,
)
from source.analysis.relationships.source_relationship_kind import (
    SourceRelationshipKind,
)
from source.analysis.relationships.source_relationship_status import (
    SourceRelationshipStatus,
)
from source.source_unit_identity import SourceUnitIdentity

"""
solid-name: SourceContractOwnersResolver
solid-category: service
solid-spec: [SPEC-067]
solid-description: Collects a declaration's inheritance hosts and extensions, retaining possible ownership while requiring a unique target to follow a selected extension.
"""


class SourceContractOwnersResolver:
    def resolve(
        self, inventory: SourceRelationshipInventory, declaration: SourceUnitIdentity
    ) -> list[SourceUnitIdentity]:
        extensions = [
            link
            for link in inventory.relationships
            if link.reference.kind is SourceRelationshipKind.EXTENSION_TARGET
        ]
        nominal = next(
            (
                link.candidates[0]
                for link in extensions
                if link.reference.owner == declaration
                and link.status is SourceRelationshipStatus.CANDIDATE
                and len(link.candidates) == 1
            ),
            declaration,
        )
        return list(
            dict.fromkeys(
                [
                    declaration,
                    nominal,
                    *(
                        link.reference.owner
                        for link in extensions
                        if nominal in link.candidates
                    ),
                ]
            )
        )
