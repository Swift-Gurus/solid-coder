"""Maps shell tool names to the tool input field holding the command text."""

from collections.abc import Mapping

"""
solid-name: ShellCommandFields
solid-category: service
solid-description: Recognises shell tools and extracts their command text from the tool input.
"""


class ShellCommandFields:
    def __init__(self, fields: Mapping[str, str]) -> None:
        self._fields = fields

    def supports(self, tool_name: str) -> bool:
        return tool_name in self._fields

    def command(self, tool_name: str, tool_input: Mapping) -> str:
        return str(tool_input.get(self._fields.get(tool_name, "")) or "")
