from tool.store.tool_metadata_storing import ToolMetadataStoring

"""
solid-name: ToolMetadataStore
solid-category: service
solid-description: Stores and provides access to tool metadata.
"""


class ToolMetadataStore(ToolMetadataStoring):
    def __init__(self) -> None:
        self._tools: dict[str, dict] = {}

    def add_metadata(
        self, name: str, description: str, input_schema: dict, meta: dict | None = None
    ) -> None:
        entry: dict = {
            "name": name,
            "description": description,
            "inputSchema": input_schema,
        }
        if meta is not None:
            entry["_meta"] = meta
        self._tools[name] = entry

    def list_all(self) -> list:
        return list(self._tools.values())

    def input_schema_for(self, name: str) -> dict | None:
        metadata = self._tools.get(name)
        return metadata["inputSchema"] if metadata is not None else None
