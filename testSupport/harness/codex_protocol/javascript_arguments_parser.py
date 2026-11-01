"""Reads supported JavaScript data expressions without executing transcript code."""

import ast
import json

import tree_sitter_javascript
from pydantic import JsonValue
from source.analysis.tree_sitter_nodes_parser import TreeSitterNodesParser
from source.analysis.tree_sitter_syntax_parser import (
    SourceSyntaxParsing,
    TreeSitterSyntaxParser,
)
from tree_sitter import Language, Node, Parser, Tree

"""
solid-name: JavaScriptArgumentsParser
solid-category: test-support
solid-description: Resolves literal and helper-built MCP argument data from transcript syntax while rejecting unknown bindings, mutations and executable expressions.
"""


class JavaScriptArgumentsParser:
    def __init__(self, syntax: SourceSyntaxParsing[str, Tree] | None = None) -> None:
        self._syntax = syntax or TreeSitterSyntaxParser(
            Parser(Language(tree_sitter_javascript.language()))
        )
        self._nodes = TreeSitterNodesParser(frozenset({"comment"}), frozenset())

    def parse(self, source: str, tool: str) -> dict[str, JsonValue]:
        root = self._syntax.parse(source).root_node
        if root.has_error:
            raise RuntimeError("Invalid JavaScript submission syntax")
        nodes = self._nodes.parse(root)
        calls = [
            node
            for node in nodes
            if node.type == "call_expression"
            and (callee := node.child_by_field_name("function")) is not None
            and self._text(callee).startswith("tools.mcp__")
            and self._text(callee).rsplit("__", 1)[-1] == tool
        ]
        if len(calls) != 1:
            raise RuntimeError("Expected one matching MCP invocation per exec call")
        call = calls[0]
        if any(
            node.type
            in {
                "assignment_expression",
                "augmented_assignment_expression",
                "update_expression",
            }
            and node.start_byte < call.start_byte
            for node in nodes
        ):
            raise RuntimeError(
                "Mutating JavaScript submissions cannot be resolved statically"
            )
        bindings: dict[str, Node | JsonValue] = {}
        for statement in root.named_children:
            if statement.end_byte <= call.start_byte and statement.type not in {
                "lexical_declaration",
                "variable_declaration",
                "function_declaration",
                "comment",
                "empty_statement",
            }:
                raise RuntimeError("Unsupported JavaScript statement before submission")
            if statement.type == "function_declaration":
                bindings[self._text(statement.child_by_field_name("name"))] = statement
            elif statement.start_byte < call.start_byte and statement.type in {
                "lexical_declaration",
                "variable_declaration",
            }:
                for declaration in statement.named_children:
                    if declaration.type == "variable_declarator":
                        name = declaration.child_by_field_name("name")
                        value = declaration.child_by_field_name("value")
                        if name.type == "identifier" and value is not None:
                            bindings[self._text(name)] = value
        arguments = call.child_by_field_name("arguments").named_children
        if len(arguments) != 1:
            raise RuntimeError("Expected one MCP argument object")
        value = self._resolve(arguments[0], bindings, 0)
        if not isinstance(value, dict):
            raise TypeError("MCP invocation arguments must be an object")
        return value

    def _resolve(
        self, node: Node, bindings: dict[str, Node | JsonValue], depth: int
    ) -> JsonValue:
        if depth > 64:
            raise RuntimeError(
                "JavaScript argument resolution exceeded its depth limit"
            )
        text = self._text(node)
        children = [child for child in node.named_children if child.type != "comment"]
        if node.type in {"identifier", "shorthand_property_identifier"}:
            if text not in bindings:
                raise RuntimeError(f"Unresolved JavaScript argument identifier: {text}")
            value = bindings[text]
            return (
                self._resolve(value, bindings, depth + 1)
                if isinstance(value, Node)
                else value
            )
        if node.type in {"number", "true", "false", "null"}:
            return json.loads(text)
        if node.type == "string":
            return ast.literal_eval(text) if text.startswith("'") else json.loads(text)
        if node.type == "parenthesized_expression":
            return self._resolve(children[0], bindings, depth + 1)
        if node.type == "array":
            return [self._resolve(child, bindings, depth + 1) for child in children]
        if node.type == "object":
            result = {}
            for child in children:
                if child.type == "pair":
                    key = child.child_by_field_name("key")
                    name = (
                        self._text(key)
                        if key.type == "property_identifier"
                        else self._resolve(key, bindings, depth + 1)
                    )
                    if not isinstance(name, str):
                        raise RuntimeError(
                            "JavaScript object keys must resolve to strings"
                        )
                    result[name] = self._resolve(
                        child.child_by_field_name("value"), bindings, depth + 1
                    )
                elif child.type == "shorthand_property_identifier":
                    result[self._text(child)] = self._resolve(
                        child, bindings, depth + 1
                    )
                elif child.type == "spread_element":
                    spread = self._resolve(child.named_children[0], bindings, depth + 1)
                    if not isinstance(spread, dict):
                        raise RuntimeError(
                            "JavaScript object spread requires object data"
                        )
                    result.update(spread)
                else:
                    raise RuntimeError(
                        f"Unsupported JavaScript object member: {child.type}"
                    )
            return result
        if node.type == "computed_property_name":
            return self._resolve(children[0], bindings, depth + 1)
        if node.type == "call_expression":
            callee = node.child_by_field_name("function")
            name = self._text(callee)
            values = [
                self._resolve(child, bindings, depth + 1)
                for child in node.child_by_field_name("arguments").named_children
            ]
            if name == "JSON.parse" and len(values) == 1 and isinstance(values[0], str):
                return json.loads(values[0])
            helper = bindings.get(name)
            if not isinstance(helper, Node) or helper.type not in {
                "arrow_function",
                "function_declaration",
            }:
                raise RuntimeError("Unsupported JavaScript argument call")
            parameters = helper.child_by_field_name("parameters")
            names = (
                parameters.named_children
                if parameters is not None
                else [helper.child_by_field_name("parameter")]
            )
            if len(names) != len(values) or any(
                name is None or name.type != "identifier" for name in names
            ):
                raise RuntimeError("Unsupported JavaScript helper parameters")
            scope = bindings | dict(zip([self._text(name) for name in names], values))
            body = helper.child_by_field_name("body")
            if body.type == "statement_block":
                statements = [
                    child for child in body.named_children if child.type != "comment"
                ]
                if len(statements) != 1 or statements[0].type != "return_statement":
                    raise RuntimeError(
                        "JavaScript data helpers require one return expression"
                    )
                body = statements[0].named_children[0]
            return self._resolve(body, scope, depth + 1)
        raise RuntimeError(f"Unsupported JavaScript argument expression: {node.type}")

    def _text(self, node: Node) -> str:
        return node.text.decode("utf-8")
