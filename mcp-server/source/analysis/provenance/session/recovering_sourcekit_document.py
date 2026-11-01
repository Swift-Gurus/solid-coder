"""Adds supported native recovery to an existing semantic document."""

from pathlib import Path

from source.analysis.provenance.native.source_call_reference import SourceCallReference
from source.analysis.provenance.source_symbol_provenance import SourceSymbolResolution
from source.analysis.provenance.sourcekit_document import SemanticSymbolLookingUp
from source.analysis.provenance.sourcekit_symbol import SourceKitSymbol
from source.analysis.tree_sitter_syntax_parser import SourceSyntaxParsing

"""
solid-name: RecoveringSourceKitDocument
solid-category: decorator
solid-spec: [SPEC-075]
solid-description: Recovers unavailable semantic symbols for prospective documents.
"""


class RecoveringSourceKitDocument(SemanticSymbolLookingUp):
    def __init__(
        self,
        original: SemanticSymbolLookingUp,
        symbols: SourceSyntaxParsing[int, list[SourceKitSymbol]],
        path: Path,
    ) -> None:
        self._original = original
        self._symbols = symbols
        self._path = path

    def lookup(self, offset: int) -> list[SourceKitSymbol]:
        symbols = self._original.lookup(offset)
        if not symbols and not self._path.is_file():
            return self._symbols.parse(offset)
        return symbols

    def return_type(self, reference: SourceCallReference) -> SourceSymbolResolution:
        return self._original.return_type(reference)
