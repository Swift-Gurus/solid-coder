from findings.review_unit_kind import ReviewUnitKind
from source.analysis.matching.source_member_reference import SourceMemberReference
from source.analysis.matching.source_related_members_resolver import (
    SourceRelatedMembersResolving,
)
from source.analysis.matching.swift_synthesized_witness_matcher import (
    SwiftSynthesizedWitnessMatcher,
)
from source.analysis.relationships.source_declaration_relationship import (
    SourceDeclarationRelationship,
)
from source.analysis.relationships.source_relationship_inventory import (
    SourceRelationshipInventory,
)
from source.analysis.relationships.source_relationship_kind import (
    SourceRelationshipKind,
)
from source.analysis.relationships.source_relationship_status import (
    SourceRelationshipStatus,
)
from source.source_analysis import SourceAnalysis
from source.source_unit import SourceUnit
from source.source_unit_identity import SourceUnitIdentity

"""
solid-name: SwiftSynthesizedContractMembersResolver
solid-category: service
solid-spec: [SPEC-067]
solid-description: Resolves authored witnesses for selected compiler-synthesized Swift contracts without treating unknown inheritance as complete.
"""

_CODING_CONTRACTS = frozenset({"Codable", "Encodable", "Decodable"})
_SYNTHESIZED_CONTRACTS = _CODING_CONTRACTS | {"Equatable", "Hashable"}
_MARKER_CONTRACTS = frozenset({"Sendable"})
_RAW_ENUM_TYPES = frozenset(
    {
        "String",
        "Int",
        "Int8",
        "Int16",
        "Int32",
        "Int64",
        "UInt",
        "UInt8",
        "UInt16",
        "UInt32",
        "UInt64",
    }
)
_VALUE_TYPES = frozenset({ReviewUnitKind.STRUCT, ReviewUnitKind.ENUM})


class SwiftSynthesizedContractMembersResolver:
    def __init__(
        self,
        members: SourceRelatedMembersResolving,
        matcher: SwiftSynthesizedWitnessMatcher,
    ) -> None:
        self._members = members
        self._matcher = matcher

    def resolve(
        self,
        inventory: SourceRelationshipInventory,
        link: SourceDeclarationRelationship,
    ) -> list[SourceMemberReference] | None:
        reference = link.reference
        tokens = reference.target.tokens
        name = tokens[-1] if tokens else ""
        if (
            link.candidates
            or (tokens != [name] and tokens != ["Swift", ".", name])
            or name not in _SYNTHESIZED_CONTRACTS | _MARKER_CONTRACTS | _RAW_ENUM_TYPES
        ):
            return None
        analyses = [
            item for item in inventory.analyses if item.file_extension == ".swift"
        ]
        owner = self._find_owner(analyses, reference.owner)
        if (
            owner is None
            or any(
                token == tokens[0] and previous in {"<", ",", "each"}
                for previous, token in zip(
                    reference.generic_parameters, reference.generic_parameters[1:]
                )
            )
            or self._has_local_declaration(analyses, tokens[0])
        ):
            return None
        if name in _MARKER_CONTRACTS:
            return []
        if (
            name in _RAW_ENUM_TYPES
            and owner.kind is ReviewUnitKind.ENUM
            and owner.signature.kind == "declaration"
            and reference.target == owner.signature.inherited_types[0]
        ):
            return []
        nominal = self._nominal_owner(analyses, inventory, link, owner)
        if nominal is None:
            if name not in _CODING_CONTRACTS or not self._class_without_superclass(
                analyses, inventory, link, owner
            ):
                return None
            nominal = owner
        if name not in _SYNTHESIZED_CONTRACTS:
            return None
        return [
            candidate
            for candidate in self._members.resolve(inventory, link)
            if self._matcher.matches(name, nominal.name, candidate.member)
        ]

    def _nominal_owner(
        self,
        analyses: list[SourceAnalysis],
        inventory: SourceRelationshipInventory,
        link: SourceDeclarationRelationship,
        owner: SourceUnit,
    ) -> SourceUnit | None:
        if owner.kind in _VALUE_TYPES:
            return owner
        if owner.kind is not ReviewUnitKind.EXTENSION or link.reference.constraints:
            return None
        target = next(
            (
                item.candidates[0]
                for item in inventory.relationships
                if item.reference.kind is SourceRelationshipKind.EXTENSION_TARGET
                and item.reference.owner == link.reference.owner
                and item.status is SourceRelationshipStatus.CANDIDATE
                and len(item.candidates) == 1
            ),
            None,
        )
        nominal = self._find_owner(analyses, target) if target is not None else None
        return nominal if nominal is not None and nominal.kind in _VALUE_TYPES else None

    def _class_without_superclass(
        self,
        analyses: list[SourceAnalysis],
        inventory: SourceRelationshipInventory,
        link: SourceDeclarationRelationship,
        owner: SourceUnit,
    ) -> bool:
        if (
            owner.kind is not ReviewUnitKind.CLASS
            or owner.signature.kind != "declaration"
        ):
            return False
        first = owner.signature.inherited_types[0]
        if first == link.reference.target:
            return True
        first_link = next(
            (
                item
                for item in inventory.relationships
                if item.reference.kind is SourceRelationshipKind.INHERITED_TYPE
                and item.reference.owner == link.reference.owner
                and item.reference.target == first
            ),
            None,
        )
        if first_link is None:
            return False
        if (
            first_link.status is SourceRelationshipStatus.CANDIDATE
            and first_link.candidates
        ):
            candidate = self._find_owner(analyses, first_link.candidates[0])
            return candidate is not None and candidate.kind is ReviewUnitKind.PROTOCOL
        tokens = first.tokens
        name = tokens[-1] if tokens else ""
        return (
            not first_link.candidates
            and name in _SYNTHESIZED_CONTRACTS | _MARKER_CONTRACTS
            and (tokens == [name] or tokens == ["Swift", ".", name])
            and not self._has_local_declaration(analyses, tokens[0])
        )

    def _find_owner(
        self, analyses: list[SourceAnalysis], identity: SourceUnitIdentity
    ) -> SourceUnit | None:
        return next(
            (
                unit
                for analysis in analyses
                if analysis.source_identity == identity.source_identity
                for unit in analysis.units
                if unit.identity == identity.unit_identity
            ),
            None,
        )

    def _has_local_declaration(self, analyses: list[SourceAnalysis], name: str) -> bool:
        return any(
            name in analysis.type_aliases
            or any(
                entry.unit.kind
                not in {ReviewUnitKind.EXTENSION, ReviewUnitKind.FUNCTION}
                and entry.unit.name.strip("`") == name
                for entry in analysis.declarations
            )
            for analysis in analyses
        )
