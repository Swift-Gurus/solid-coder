from typing import Protocol

"""
solid-name: ToolInputSchemaReading
solid-category: abstraction
solid-description: Contract for reading a registered tool's input schema.
"""


class ToolInputSchemaReading(Protocol):
    def input_schema_for(self, name: str) -> dict | None: ...
