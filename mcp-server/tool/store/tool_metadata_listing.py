from typing import Protocol

"""
solid-name: ToolMetadataListing
solid-category: abstraction
solid-description: Contract for listing registered tool metadata.
"""


class ToolMetadataListing(Protocol):
    def list_all(self) -> list: ...
