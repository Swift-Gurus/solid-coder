"""Adapts native cursor evidence to semantic symbol collections."""

from source.analysis.provenance.native.native_sourcekit_cursor_info import (
    NativeSourceKitCursorInfo,
)
from source.analysis.provenance.sourcekit_symbol import SourceKitSymbol
from source.analysis.tree_sitter_syntax_parser import SourceSyntaxParsing

"""
solid-name: NativeSourceKitSymbolParser
solid-category: boundary-adapter
solid-spec: [SPEC-075]
solid-description: Exposes resolved native cursor symbols through the shared symbol contract.
"""


class NativeSourceKitSymbolParser(SourceSyntaxParsing[int, list[SourceKitSymbol]]):
    def __init__(
        self, document: SourceSyntaxParsing[int | str, NativeSourceKitCursorInfo]
    ) -> None:
        self._document = document

    def parse(self, source: int) -> list[SourceKitSymbol]:
        symbol = self._document.parse(source)
        return [symbol] if symbol.symbol_id else []
