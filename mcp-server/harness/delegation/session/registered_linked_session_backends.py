from collections.abc import Mapping
from typing import Protocol

from harness.delegation.session.linked_session_backend import LinkedSessionBackend

"""
solid-name: LinkedSessionBackendSelecting
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for selecting a project-configured linked session backend.
"""


class LinkedSessionBackendSelecting(Protocol):
    def select(self, name: str) -> LinkedSessionBackend: ...


"""
solid-name: RegisteredLinkedSessionBackends
solid-category: service
solid-spec: [SPEC-080]
solid-description: Resolves a linked session backend with the configured fallback.
"""


class RegisteredLinkedSessionBackends(LinkedSessionBackendSelecting):
    def __init__(
        self,
        backends: Mapping[str, LinkedSessionBackend],
        fallback: LinkedSessionBackend,
    ) -> None:
        self._backends = backends
        self._fallback = fallback

    def select(self, name: str) -> LinkedSessionBackend:
        return self._backends.get(name.lower(), self._fallback)
