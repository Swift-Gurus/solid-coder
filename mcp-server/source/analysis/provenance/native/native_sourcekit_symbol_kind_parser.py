"""Maps provider-authored native categories to the shared semantic categories."""

from source.analysis.provenance.semantic_symbol_kind import SemanticSymbolKind
from source.analysis.tree_sitter_syntax_parser import SourceSyntaxParsing

"""
solid-name: NativeSourceKitSymbolKindParser
solid-category: parser
solid-spec: [SPEC-075]
solid-description: Translates supported native symbol categories into shared semantic categories.
"""


class NativeSourceKitSymbolKindParser(
    SourceSyntaxParsing[str | None, SemanticSymbolKind | None]
):
    def parse(self, source: str | None) -> SemanticSymbolKind | None:
        if source is None:
            return None
        return {
            "source.lang.swift.decl.class": SemanticSymbolKind.CLASS,
            "source.lang.swift.decl.protocol": SemanticSymbolKind.INTERFACE,
            "source.lang.swift.decl.struct": SemanticSymbolKind.STRUCT,
            "source.lang.swift.decl.enum": SemanticSymbolKind.ENUM,
            "source.lang.swift.decl.enumelement": SemanticSymbolKind.ENUM_MEMBER,
            "source.lang.swift.decl.function.method.instance": SemanticSymbolKind.METHOD,
            "source.lang.swift.decl.function.method.static": SemanticSymbolKind.METHOD,
            "source.lang.swift.decl.function.method.class": SemanticSymbolKind.METHOD,
            "source.lang.swift.decl.function.free": SemanticSymbolKind.FUNCTION,
            "source.lang.swift.decl.function.constructor": SemanticSymbolKind.CONSTRUCTOR,
            "source.lang.swift.decl.var.instance": SemanticSymbolKind.PROPERTY,
            "source.lang.swift.decl.var.static": SemanticSymbolKind.PROPERTY,
            "source.lang.swift.decl.var.class": SemanticSymbolKind.PROPERTY,
            "source.lang.swift.decl.var.local": SemanticSymbolKind.VARIABLE,
            "source.lang.swift.decl.var.global": SemanticSymbolKind.VARIABLE,
            "source.lang.swift.decl.var.parameter": SemanticSymbolKind.VARIABLE,
            "source.lang.swift.decl.generic_type_param": SemanticSymbolKind.TYPE_PARAMETER,
        }.get(source.replace(".ref.", ".decl."))
