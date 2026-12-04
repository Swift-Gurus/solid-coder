"""Resolves constant path and mode expressions in a Python program."""

import ast
from collections.abc import Mapping
from typing import Protocol

"""
solid-name: PythonAstValueResolving
solid-category: abstraction
solid-description: Contract for resolving known constant expressions within inline Python.
"""


class PythonAstValueResolving(Protocol):
    def resolve(
        self, expression: ast.expr | None, values: Mapping[str, str]
    ) -> str: ...


"""
solid-name: PythonAstValueResolver
solid-category: utility
solid-description: Resolves constant strings and paths within Python expressions.
"""


class PythonAstValueResolver:
    def resolve(self, expression: ast.expr | None, values: Mapping[str, str]) -> str:
        match expression:
            case ast.Constant(value=str() as value):
                return value
            case ast.Name(id=name):
                return values.get(name, "")
            case ast.BinOp(op=ast.Div(), right=leaf):
                return self.resolve(leaf, values)
            case ast.Call(
                func=ast.Name(id="Path") | ast.Attribute(attr="Path"), args=[*_, leaf]
            ):
                return self.resolve(leaf, values)
            case _:
                return ""
