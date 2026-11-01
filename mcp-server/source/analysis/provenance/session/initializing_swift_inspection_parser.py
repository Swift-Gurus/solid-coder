"""Ensures semantic readiness before delegating inspection interpretation."""

from source.analysis.provenance.session.sourcekit_inspection_session import (
    SourceKitInspectionSession,
)
from source.analysis.provenance.source_type_inspection_provenance import (
    SourceTypeInspectionProvenance,
)
from source.analysis.tree_sitter_syntax_parser import SourceSyntaxParsing
from source.analysis.type_inspections.source_type_inspection import SourceTypeInspection

"""
solid-name: InitializingSwiftInspectionParser
solid-category: decorator
solid-spec: [SPEC-075]
solid-description: Ensures the batch semantic session is ready before delegating inspection parsing.
"""


class InitializingSwiftInspectionParser(
    SourceSyntaxParsing[SourceTypeInspection, SourceTypeInspectionProvenance]
):
    def __init__(
        self,
        original: SourceSyntaxParsing[
            SourceTypeInspection, SourceTypeInspectionProvenance
        ],
        session: SourceKitInspectionSession,
    ) -> None:
        self._original = original
        self._session = session

    def parse(self, source: SourceTypeInspection) -> SourceTypeInspectionProvenance:
        self._session.ensure_ready()
        return self._original.parse(source)
