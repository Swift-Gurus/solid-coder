"""Reads Python calls with known constant bindings from their source."""

import ast
from collections.abc import Callable, Iterable, Iterator, Mapping
from typing import Protocol

from hooks.shell_write.python_ast_value_resolver import PythonAstValueResolving

"""
solid-name: PythonAstCallReading
solid-category: abstraction
solid-description: Contract for reading Python calls and the constant bindings visible at each call.
"""


class PythonAstCallReading(Protocol):
    def read(self, program: str) -> Iterator[tuple[ast.Call, Mapping[str, str]]]: ...


"""
solid-name: PythonAstCallReader
solid-category: utility
solid-description: Enumerates Python calls with constant bindings tracked in the order they appear.
"""


class PythonAstCallReader:
    def __init__(
        self, nodes: Callable[[str], Iterable[ast.AST]], values: PythonAstValueResolving
    ) -> None:
        self._nodes = nodes
        self._values = values

    def read(self, program: str) -> Iterator[tuple[ast.Call, Mapping[str, str]]]:
        try:
            nodes = self._nodes(program)
        except SyntaxError:
            return

        expressions = (node for node in nodes if isinstance(node, ast.expr | ast.stmt))
        bindings: dict[str, str] = {}
        for node in sorted(
            expressions, key=lambda node: (node.lineno, node.col_offset)
        ):
            match node:
                case ast.Assign(targets=targets, value=value):
                    self._bind(targets, value, bindings)
                case ast.AnnAssign(target=target, value=value):
                    self._bind([target], value, bindings)
                case ast.Call():
                    yield node, bindings.copy()

    def _bind(
        self, targets: list[ast.expr], value: ast.expr | None, bindings: dict[str, str]
    ) -> None:
        resolved = self._values.resolve(value, bindings)
        for target in targets:
            if isinstance(target, ast.Name):
                bindings[target.id] = resolved
