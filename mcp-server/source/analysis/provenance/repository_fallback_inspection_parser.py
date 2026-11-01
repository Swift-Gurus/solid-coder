"""Routes missing semantic facts to an injected repository enrichment parser."""

from pathlib import Path

from source.analysis.provenance.source_declaration_ownership_resolver import (
    SourceSymbolOwnershipResolving,
)
from source.analysis.provenance.source_type_inspection_provenance import (
    SourceTypeInspectionProvenance,
)
from source.analysis.provenance.source_unresolved_symbol import SourceUnresolvedSymbol
from source.analysis.tree_sitter_syntax_parser import SourceSyntaxParsing
from source.analysis.type_inspections.source_type_inspection import SourceTypeInspection

"""
solid-name: RepositoryFallbackInspectionParser
solid-category: decorator
solid-spec: [SPEC-075]
solid-description: Delegates unresolved inspection roles to repository enrichment after primary parsing or recognized provider unavailability.
"""


class RepositoryFallbackInspectionParser(
    SourceSyntaxParsing[SourceTypeInspection, SourceTypeInspectionProvenance]
):
    def __init__(
        self,
        primary: SourceSyntaxParsing[
            SourceTypeInspection, SourceTypeInspectionProvenance
        ],
        repository: SourceSyntaxParsing[
            SourceTypeInspectionProvenance, SourceTypeInspectionProvenance
        ],
        unresolved: SourceSymbolOwnershipResolving[SourceUnresolvedSymbol],
        project_root: Path,
        recoverable_errors: tuple[type[Exception], ...],
    ) -> None:
        self._primary = primary
        self._repository = repository
        self._unresolved = unresolved
        self._project_root = project_root
        self._recoverable_errors = recoverable_errors

    def parse(self, source: SourceTypeInspection) -> SourceTypeInspectionProvenance:
        try:
            original = self._primary.parse(source)
        except self._recoverable_errors as error:
            reason = f"Semantic provider unavailable: {error}"
            unknown = self._unresolved.resolve(
                SourceUnresolvedSymbol(reason=reason), self._project_root
            )
            original = SourceTypeInspectionProvenance(
                inspection=source,
                value=unknown,
                contract=unknown,
                destination=unknown,
                verified=False,
                limitations=[reason],
                attempt_diagnostics=[reason],
            )
        if original.inspection != source:
            raise ValueError("The primary parser changed the prepared inspection.")
        if original.verified or not any(
            role.resolution.kind == "unresolved"
            for role in (original.value, original.contract, original.destination)
        ):
            return original
        return self._repository.parse(original)
