"""Formats individual TOML configuration key segments."""

from collections.abc import Callable

from llama.json_serializer import JsonSerializing

"""
solid-name: CodexConfigKeyFormatter
solid-category: utility
solid-description: Produces Codex-compatible TOML configuration key segments.
"""


class CodexConfigKeyFormatter:
    def __init__(
        self,
        is_bare: Callable[[str], object | None],
        serializer: JsonSerializing,
    ) -> None:
        self._is_bare = is_bare
        self._serializer = serializer

    def format(self, name: str) -> str:
        return name if self._is_bare(name) else self._serializer.serialize(name)
