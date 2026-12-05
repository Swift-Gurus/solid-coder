"""Scopes metadata to one tool invocation."""

from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar

from transport.call_meta_providing import CallMetaProviding

"""
solid-name: RequestToolMetadata
solid-category: service
solid-spec: [SPEC-081]
solid-description: Exposes metadata only within the request that supplied it.
"""


class RequestToolMetadata(CallMetaProviding):
    def __init__(self, metadata: ContextVar[dict | None]) -> None:
        self._metadata = metadata

    def get_current_call_meta(self) -> dict:
        return self._metadata.get() or {}

    @contextmanager
    def bind(self, meta: dict | None) -> Iterator[None]:
        token = self._metadata.set(meta)
        try:
            yield
        finally:
            self._metadata.reset(token)
