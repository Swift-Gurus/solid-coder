"""Decodes list entries through an injected item decoder."""

from typing import Generic, TypeVar

from harness.serialization.structured_model_decoding import StructuredModelDecoding

ItemT = TypeVar("ItemT")

"""
solid-name: ListModelDecoder
solid-category: boundary
solid-description: Decodes ordered input collections through a per-item contract while preserving source positions.
"""


class ListModelDecoder(StructuredModelDecoding[list[ItemT]], Generic[ItemT]):
    def __init__(self, item_decoder: StructuredModelDecoding[ItemT]) -> None:
        self._item_decoder = item_decoder

    def decode(self, value: object, description: str) -> list[ItemT]:
        entries = value if isinstance(value, list) else []
        return [self._item_decoder.decode(entry, description) for entry in entries]
