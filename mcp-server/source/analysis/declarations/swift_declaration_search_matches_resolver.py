"""Matches declaration names for Swift inheritance discovery."""

from source.analysis.declarations.swift_type_declaration_names import (
    SwiftTypeDeclarationNames,
)
from source.analysis.tree_sitter_syntax_parser import SourceSyntaxParsing
from source.repository_source_unit import RepositorySourceUnit
from source.source_search_match import SourceSearchMatch
from source.source_search_match_kind import SourceSearchMatchKind
from source.source_search_matches_resolving import SourceSearchMatchesResolving
from source.source_search_query import SourceSearchQuery
from tree_sitter import Tree

"""
solid-name: SwiftDeclarationSearchMatchesResolver
solid-category: service
solid-spec: [SPEC-057]
solid-description: Uses declared Swift type names to keep incidental references out of bounded contract discovery.
"""


class SwiftDeclarationSearchMatchesResolver(SourceSearchMatchesResolving):
    def __init__(
        self,
        syntax: SourceSyntaxParsing[str, Tree],
        declarations: SwiftTypeDeclarationNames,
    ) -> None:
        self._syntax = syntax
        self._declarations = declarations

    def resolve(
        self, unit: RepositorySourceUnit, queries: list[SourceSearchQuery]
    ) -> list[SourceSearchMatch]:
        potential_matches = [
            (query.id, term)
            for query in queries
            for term in dict.fromkeys(query.terms)
            if term in unit.file_content
        ]
        if not potential_matches:
            return []
        names = self._declarations.declared_in(
            self._syntax.parse(unit.file_content).root_node
        )
        return [
            SourceSearchMatch(
                query_id=query_id, term=term, kind=SourceSearchMatchKind.SYMBOL
            )
            for query_id, term in potential_matches
            if term in names
        ]
