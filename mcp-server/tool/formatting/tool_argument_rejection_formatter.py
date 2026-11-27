from serialization.json_serializer import JsonSerializing
from tool.formatting.tool_argument_rejection_formatting import (
    ToolArgumentRejectionFormatting,
)

"""
solid-name: ToolArgumentRejectionFormatter
solid-category: service
solid-description: Presents tool argument rejections and correction guidance.
"""


class ToolArgumentRejectionFormatter(ToolArgumentRejectionFormatting):
    def __init__(self, serializer: JsonSerializing) -> None:
        self._serializer = serializer

    def format(self, name: str, schema: dict, errors: list[str]) -> dict:
        details = "\n".join(errors)
        expected = self._serializer.serialize(schema, indent=2)
        text = (
            f"Rejected: invalid arguments for {name}.\n{details}\n\n"
            f"Expected outer argument schema:\n{expected}\n\n"
            "The tool handler was not invoked. No tool execution occurred. "
            "Correct the arguments and retry the same tool call, retaining its "
            "existing run identifier where applicable."
        )
        return {"content": [{"type": "text", "text": text}], "isError": True}
