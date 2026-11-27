from harness.schema.json_schema_validating import JsonSchemaValidating
from tool.formatting.tool_argument_rejection_formatting import (
    ToolArgumentRejectionFormatting,
)
from tool.handling.tools_call_handling import ToolsCallHandling
from tool.store.tool_input_schema_reading import ToolInputSchemaReading

"""
solid-name: SchemaValidatingToolsCallHandler
solid-category: service
solid-description: Validates MCP tool arguments before allowing execution.
"""


class SchemaValidatingToolsCallHandler(ToolsCallHandling):
    def __init__(
        self,
        delegate: ToolsCallHandling,
        schemas: ToolInputSchemaReading,
        validator: JsonSchemaValidating,
        rejection: ToolArgumentRejectionFormatting,
    ) -> None:
        self._delegate = delegate
        self._schemas = schemas
        self._validator = validator
        self._rejection = rejection

    def handle(self, name: str, arguments: dict, meta: dict | None) -> dict:
        schema = self._schemas.input_schema_for(name)
        if schema is not None:
            result = self._validator.validate(schema, arguments)
            if not result.ok:
                return self._rejection.format(name, schema, result.errors)
        return self._delegate.handle(name, arguments, meta)
