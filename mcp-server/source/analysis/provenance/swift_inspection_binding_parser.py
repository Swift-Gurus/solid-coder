"""Locates supported lexical Swift bindings through injected syntax lookup."""

from collections.abc import Callable

from source.analysis.declarations.source_scope import SourceScope
from source.analysis.tree_sitter_syntax_parser import SourceSyntaxParsing
from source.analysis.type_inspections.source_type_inspection import SourceTypeInspection
from tree_sitter import Node

"""
solid-name: SwiftInspectionBindingParser
solid-category: boundary-adapter
solid-spec: [SPEC-075]
solid-description: Locates visible operand binding names through lexical ancestry while preserving unsupported or ambiguous associations as unavailable.
"""


class SwiftInspectionBindingParser(
    SourceSyntaxParsing[SourceTypeInspection, Node | None]
):
    def __init__(
        self,
        lookup: Callable[[int, int], Node | None],
        names: SourceSyntaxParsing[Node, list[Node]],
        scopes: SourceSyntaxParsing[Node, list[SourceScope]],
    ) -> None:
        self._lookup = lookup
        self._names = names
        self._scopes = scopes

    def parse(self, source: SourceTypeInspection) -> Node | None:
        if source.operand_range is None:
            return None
        operand = self._lookup(source.operand_range.start, source.operand_range.end)
        if operand is None or operand.type != "simple_identifier" or operand.has_error:
            return None
        visible = self._scopes.parse(operand)
        scope = operand.parent
        while scope is not None:
            if scope.type in {
                "lambda_literal",
                "for_statement",
                "switch_entry",
                "catch_block",
            }:
                return None
            if scope.type in {"if_statement", "guard_statement"} and not any(
                condition.start_byte <= operand.start_byte < condition.end_byte
                for condition in scope.children_by_field_name("condition")
            ):
                return None
            matches = [
                name
                for declaration in scope.named_children
                if declaration.type in {"parameter", "property_declaration"}
                and (
                    scope.type == "class_body"
                    or declaration.end_byte <= operand.start_byte
                )
                for name in self._names.parse(declaration)
                if name.text == operand.text
                and visible[: len(self._scopes.parse(name))] == self._scopes.parse(name)
            ]
            if matches:
                return matches[0] if len(matches) == 1 else None
            scope = scope.parent
        return None
