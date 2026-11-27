from rpc.no_arg_rpc_handling import NoArgRpcHandling
from tool.store.tool_metadata_listing import ToolMetadataListing

"""
solid-name: ToolsListHandler
solid-category: service
solid-description: Provides the collection of available tools.
"""


class ToolsListHandler(NoArgRpcHandling):
    def __init__(self, metadata: ToolMetadataListing) -> None:
        self._metadata = metadata

    def handle(self) -> dict:
        return {"tools": self._metadata.list_all()}
