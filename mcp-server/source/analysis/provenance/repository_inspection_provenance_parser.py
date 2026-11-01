"""Enriches missing inspection roles from bounded, exact repository source facts."""

from pathlib import Path

from harness.operation.operation_handling import OperationHandling
from harness.storage.content_hashing import ContentHashing
from source.analysis.operations.source_candidate_analyses import SourceCandidateAnalyses
from source.analysis.provenance.source_declaration_ownership_resolver import (
    SourceSymbolOwnershipResolving,
)
from source.analysis.provenance.source_repository_declaration_symbol import (
    SourceRepositoryDeclarationSymbol,
)
from source.analysis.provenance.source_symbol_ownership import SourceSymbolOwnership
from source.analysis.provenance.source_symbol_provenance import (
    SourceSymbolProvenance,
    SourceSymbolResolution,
)
from source.analysis.provenance.source_type_inspection_provenance import (
    SourceTypeInspectionProvenance,
)
from source.analysis.provenance.source_unresolved_symbol import SourceUnresolvedSymbol
from source.analysis.relationships.source_declaration_reference import (
    SourceDeclarationReference,
)
from source.analysis.relationships.source_reference_candidate_resolving import (
    SourceReferenceCandidateResolving,
)
from source.analysis.relationships.source_relationship_kind import (
    SourceRelationshipKind,
)
from source.analysis.relationships.source_relationship_status import (
    SourceRelationshipStatus,
)
from source.analysis.signatures.source_type_reference import SourceTypeReference
from source.analysis.tree_sitter_syntax_parser import SourceSyntaxParsing
from source.analysis.type_inspections.source_type_inspection import SourceTypeInspection
from source.analysis.type_inspections.source_type_inspection_kind import (
    SourceTypeInspectionKind,
)
from source.read_source_candidates_input import ReadSourceCandidatesInput
from source.repository_source_snapshot import RepositorySourceSnapshot
from source.source_analysis_decision import SourceAnalysisDecision
from source.source_line_range import SourceLineRange
from source.source_search_context import SourceSearchContext
from source.source_search_input import SourceSearchInput
from source.source_search_output import SourceSearchOutput
from source.source_search_query import SourceSearchQuery
from source.source_unit_identity import SourceUnitIdentity
from tree_sitter import Node

"""
solid-name: RepositoryInspectionProvenanceParser
solid-category: boundary-adapter
solid-spec: [SPEC-075]
solid-description: Associates supported explicit inspection references with bounded analyzed repository declarations while preserving primary evidence and unavailable facts.
"""


class RepositoryInspectionProvenanceParser(
    SourceSyntaxParsing[SourceTypeInspectionProvenance, SourceTypeInspectionProvenance]
):
    def __init__(
        self,
        snapshot: RepositorySourceSnapshot,
        project_root: Path,
        bindings: SourceSyntaxParsing[SourceTypeInspection, Node | None],
        annotations: SourceSyntaxParsing[int, Node | None],
        positions: SourceSyntaxParsing[Node, int | None],
        spans: SourceSyntaxParsing[Node, SourceLineRange],
        search: OperationHandling[SourceSearchInput, SourceSearchOutput],
        analyses: OperationHandling[ReadSourceCandidatesInput, SourceCandidateAnalyses],
        references: SourceReferenceCandidateResolving,
        ownership: SourceSymbolOwnershipResolving[SourceSymbolResolution],
        hasher: ContentHashing,
        max_candidates: int,
        max_bytes_per_candidate: int,
    ) -> None:
        self._snapshot = snapshot
        self._root = project_root
        self._bindings = bindings
        self._annotations = annotations
        self._positions = positions
        self._spans = spans
        self._search = search
        self._analyses = analyses
        self._references = references
        self._ownership = ownership
        self._hasher = hasher
        self._max_candidates = max_candidates
        self._max_bytes = max_bytes_per_candidate
        self._cache: dict[tuple[str, ...], SourceCandidateAnalyses] = {}

    def parse(
        self, source: SourceTypeInspectionProvenance
    ) -> SourceTypeInspectionProvenance:
        inspection = source.inspection
        value, contract, destination = source.value, source.contract, source.destination
        binding = self._bindings.parse(inspection)
        if binding is not None:
            if value.resolution.kind == "unresolved":
                value = self._declaration(
                    SourceUnitIdentity(
                        source_identity=self._snapshot.source_identity,
                        unit_identity=f"binding:{binding.start_byte}:{binding.end_byte}",
                    ),
                    self._snapshot.path,
                    self._snapshot.content,
                    self._spans.parse(binding),
                )
            if contract.resolution.kind == "unresolved":
                annotation = self._annotations.parse(binding.start_byte)
                position = (
                    self._positions.parse(annotation)
                    if annotation is not None
                    else None
                )
                if position is not None:
                    name = annotation.descendant_for_byte_range(position, position)
                    if (
                        name is not None
                        and name.text
                        and name.parent is not None
                        and name.parent.type == "user_type"
                        and len(
                            [
                                child
                                for child in name.parent.named_children
                                if not child.is_extra
                            ]
                        )
                        == 1
                    ):
                        contract = self._reference(
                            [name.text.decode("utf-8")], inspection
                        )
        if (
            destination.resolution.kind == "unresolved"
            and inspection.destination_range is not None
        ):
            destination = self._reference(inspection.target_tokens, inspection)
        required = [value, contract]
        if inspection.kind is not SourceTypeInspectionKind.TYPE_QUERY:
            required.append(destination)
        previous_reasons = {
            role.reason for role in (source.value, source.contract, source.destination)
        }
        limitations = list(
            dict.fromkeys(
                [
                    *(
                        reason
                        for reason in source.limitations
                        if reason not in previous_reasons
                    ),
                    *(
                        role.reason
                        for role in required
                        if role.ownership
                        not in {
                            SourceSymbolOwnership.DEVELOPER,
                            SourceSymbolOwnership.EXTERNAL,
                        }
                    ),
                ]
            )
        )
        return source.model_copy(
            update={
                "value": value,
                "contract": contract,
                "destination": destination,
                "verified": not limitations,
                "limitations": limitations,
            }
        )

    def _reference(
        self, tokens: list[str], inspection: SourceTypeInspection
    ) -> SourceSymbolProvenance:
        if len(tokens) != 1:
            return self._ownership.resolve(
                SourceUnresolvedSymbol(
                    reason="Qualified or composite references require semantic binding."
                ),
                self._root,
            )
        key = tuple(tokens)
        if key not in self._cache:
            context = SourceSearchContext(sources=[self._snapshot])
            found = self._search.execute(
                SourceSearchInput(
                    queries=[SourceSearchQuery(id=tokens[0], terms=tokens)],
                    context=context,
                    included_file_extensions=[".swift"],
                    max_candidates=self._max_candidates,
                )
            )
            analyzed = self._analyses.execute(
                ReadSourceCandidatesInput(
                    candidates=found.candidates,
                    context=context,
                    max_bytes_per_candidate=self._max_bytes,
                )
            )
            if len(found.candidates) >= self._max_candidates:
                analyzed = analyzed.model_copy(
                    update={
                        "limitations": [
                            *analyzed.limitations,
                            "The candidate bound cannot establish a unique declaration.",
                        ],
                    }
                )
            self._cache[key] = analyzed
        analyzed = self._cache[key]
        incomplete = analyzed.limitations or [
            "Candidate source analysis is incomplete."
            for analysis in analyzed.analyses
            if analysis.decision is not SourceAnalysisDecision.PARSED
        ]
        if incomplete:
            return self._ownership.resolve(
                SourceUnresolvedSymbol(reason="; ".join(incomplete)), self._root
            )
        owners = [
            unit
            for analysis in analyzed.analyses
            if analysis.source_identity == str(self._snapshot.path)
            for unit in analysis.units
            if unit.start_offset <= inspection.start_offset < unit.end_offset
        ]
        if not owners:
            return self._ownership.resolve(
                SourceUnresolvedSymbol(
                    reason="The exact inspected source has no supported lexical owner."
                ),
                self._root,
            )
        owner = min(owners, key=lambda unit: unit.end_offset - unit.start_offset)
        reference = SourceDeclarationReference(
            owner=SourceUnitIdentity(
                source_identity=str(self._snapshot.path), unit_identity=owner.identity
            ),
            kind=SourceRelationshipKind.TYPE_REFERENCE,
            target=SourceTypeReference(tokens=tokens, span=inspection.span),
        )
        relationship = self._references.resolve(reference, analyzed.analyses)
        if relationship.status is not SourceRelationshipStatus.CANDIDATE:
            return self._ownership.resolve(
                SourceUnresolvedSymbol(
                    kind="ambiguous"
                    if relationship.status is SourceRelationshipStatus.AMBIGUOUS
                    else "unresolved",
                    reason=relationship.reason,
                ),
                self._root,
            )
        (identity,) = relationship.candidates
        analysis = next(
            item
            for item in analyzed.analyses
            if item.source_identity == identity.source_identity
        )
        unit = next(
            item for item in analysis.units if item.identity == identity.unit_identity
        )
        exact = next(
            item
            for item in analyzed.sources
            if item.virtual_path == identity.source_identity
        )
        return self._declaration(
            identity, Path(exact.virtual_path), exact.text, unit.span
        )

    def _declaration(
        self,
        identity: SourceUnitIdentity,
        path: Path,
        content: str,
        span: SourceLineRange,
    ) -> SourceSymbolProvenance:
        fact = self._ownership.resolve(
            SourceRepositoryDeclarationSymbol(
                identity=identity,
                declaration_path=path,
                content_sha256=self._hasher.hash(content.encode("utf-8")),
                span=span,
            ),
            self._root,
        )
        return fact.model_copy(
            update={
                "reason": f"{fact.reason} Exact repository source {identity.source_identity}, declaration {identity.unit_identity}, lines {span.start}-{span.end}.",
            }
        )
