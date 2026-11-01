"""Shares one lazy native document across semantic query capabilities."""

from contextlib import AbstractContextManager, ExitStack

from source.analysis.provenance.native.native_sourcekit_cursor_info import (
    NativeSourceKitCursorInfo,
)
from source.analysis.tree_sitter_syntax_parser import SourceSyntaxParsing

"""
solid-name: NativeSourceKitSessionParser
solid-category: boundary-adapter
solid-spec: [SPEC-075]
solid-description: Provides cursor queries through one batch-owned native session.
"""


class NativeSourceKitSessionParser(
    SourceSyntaxParsing[int | str, NativeSourceKitCursorInfo]
):
    def __init__(
        self,
        session: AbstractContextManager[
            SourceSyntaxParsing[int | str, NativeSourceKitCursorInfo]
        ],
        scope: ExitStack,
    ) -> None:
        self._session = session
        self._scope = scope
        self._document: (
            SourceSyntaxParsing[int | str, NativeSourceKitCursorInfo] | None
        ) = None

    def parse(self, source: int | str) -> NativeSourceKitCursorInfo:
        if self._document is None:
            self._document = self._scope.enter_context(self._session)
        return self._document.parse(source)
