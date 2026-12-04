"""Reads declared Swift type names shared by discovery and source analysis."""

from source.analysis.tree_sitter_syntax_parser import SourceSyntaxParsing
from tree_sitter import Node

"""
solid-name: SwiftTypeDeclarationNames
solid-category: boundary-adapter
solid-spec: [SPEC-057]
solid-description: Reads Swift type declarations, extension targets, and type aliases from syntax without treating references as declarations.
"""


class SwiftTypeDeclarationNames:
    def __init__(self, nodes: SourceSyntaxParsing[Node, list[Node]]) -> None:
        self._nodes = nodes

    def declared_in(self, root: Node) -> set[str]:
        return {
            name
            for node in self._nodes.parse(root)
            if node.type == "typealias_declaration"
            or node.child_by_field_name("declaration_kind") is not None
            if (name := self._name(node)) is not None
        }

    def type_aliases_in(self, root: Node) -> set[str]:
        return {
            name
            for node in self._nodes.parse(root)
            if node.type == "typealias_declaration"
            if (name := self._name(node)) is not None
        }

    def _name(self, node: Node) -> str | None:
        name = node.child_by_field_name("name")
        if name is None or name.is_missing or not name.text:
            return None
        return name.text.decode("utf-8").strip("`")
