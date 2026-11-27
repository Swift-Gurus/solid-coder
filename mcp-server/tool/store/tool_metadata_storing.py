from typing import Protocol

from tool.store.tool_input_schema_reading import ToolInputSchemaReading
from tool.store.tool_metadata_listing import ToolMetadataListing
from tool.store.tool_metadata_recording import ToolMetadataRecording

"""
solid-name: ToolMetadataStoring
solid-category: abstraction
solid-description: Contract for combined tool metadata registration and discovery.
"""


class ToolMetadataStoring(
    ToolMetadataRecording, ToolMetadataListing, ToolInputSchemaReading, Protocol
):
    pass
