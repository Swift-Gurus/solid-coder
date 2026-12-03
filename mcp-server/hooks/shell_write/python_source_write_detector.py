"""Detects statically identifiable writes to Python source by inline Python programs."""

import ast
from collections.abc import Mapping
from typing import Protocol

from hooks.shell_write.python_ast_call_reader import PythonAstCallReading
from hooks.shell_write.python_ast_value_resolver import PythonAstValueResolving

"""
solid-name: PythonWriteDetecting
solid-category: abstraction
solid-description: Contract for recognizing Python source edits in a Python program.
"""


class PythonWriteDetecting(Protocol):
    def writes_source(self, program: str) -> bool: ...


"""
solid-name: PythonSourceWriteDetector
solid-category: service
solid-description: Recognizes writes to statically identifiable Python source paths within inline programs.
"""


class PythonSourceWriteDetector:
    def __init__(
        self, calls: PythonAstCallReading, values: PythonAstValueResolving
    ) -> None:
        self._calls = calls
        self._values = values

    def writes_source(self, program: str) -> bool:
        return any(
            self._writes_file(call, bindings)
            for call, bindings in self._calls.read(program)
        )

    def _writes_file(self, call: ast.Call, values: Mapping[str, str]) -> bool:
        match call.func:
            case (
                ast.Name(id="open")
                | ast.Attribute(value=ast.Name(id="io" | "builtins"), attr="open")
            ):
                file = self._argument(call, 0, "file")
                mode = self._argument(call, 1, "mode")
            case ast.Attribute(value=file, attr="open"):
                mode = self._argument(call, 0, "mode")
            case ast.Attribute(value=file, attr="write_text" | "write_bytes"):
                return self._values.resolve(file, values).lower().endswith(".py")
            case _:
                return False

        resolved_mode = self._values.resolve(mode, values)
        return self._values.resolve(file, values).lower().endswith(".py") and any(
            flag in resolved_mode for flag in "wax+"
        )

    def _argument(self, call: ast.Call, index: int, name: str) -> ast.expr | None:
        positional = call.args[index] if index < len(call.args) else None
        return next((kw.value for kw in call.keywords if kw.arg == name), positional)
