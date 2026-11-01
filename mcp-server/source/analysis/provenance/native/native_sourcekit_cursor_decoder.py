"""Combines typed native identity and category decoding."""

from harness.serialization.structured_model_decoding import StructuredModelDecoding
from source.analysis.provenance.native.native_sourcekit_cursor_info import (
    NativeSourceKitCursorInfo,
)
from source.analysis.provenance.native.native_sourcekit_wire_kind import (
    NativeSourceKitWireKind,
)
from source.analysis.provenance.semantic_symbol_kind import SemanticSymbolKind
from source.analysis.tree_sitter_syntax_parser import SourceSyntaxParsing

"""
solid-name: NativeSourceKitCursorDecoder
solid-category: boundary-adapter
solid-spec: [SPEC-075]
solid-description: Decodes native cursor evidence with provider-authored semantic categories.
"""


class NativeSourceKitCursorDecoder(StructuredModelDecoding[NativeSourceKitCursorInfo]):
    def __init__(
        self,
        symbols: StructuredModelDecoding[NativeSourceKitCursorInfo],
        categories: StructuredModelDecoding[NativeSourceKitWireKind],
        kinds: SourceSyntaxParsing[str | None, SemanticSymbolKind | None],
    ) -> None:
        self._symbols = symbols
        self._categories = categories
        self._kinds = kinds

    def decode(self, value: object, description: str) -> NativeSourceKitCursorInfo:
        symbol = self._symbols.decode(value, description)
        category = self._categories.decode(value, description)
        return symbol.model_copy(update={"kind": self._kinds.parse(category.kind)})
