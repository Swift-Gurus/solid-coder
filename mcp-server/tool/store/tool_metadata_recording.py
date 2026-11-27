from typing import Protocol

"""
solid-name: ToolMetadataRecording
solid-category: abstraction
solid-description: Contract for recording tool metadata.
"""


class ToolMetadataRecording(Protocol):
    def add_metadata(
        self, name: str, description: str, input_schema: dict, meta: dict | None = None
    ) -> None: ...
