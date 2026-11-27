from typing import Protocol

"""
solid-name: ToolArgumentRejectionFormatting
solid-category: abstraction
solid-description: Contract for reporting recoverable tool argument rejection.
"""


class ToolArgumentRejectionFormatting(Protocol):
    def format(self, name: str, schema: dict, errors: list[str]) -> dict: ...
