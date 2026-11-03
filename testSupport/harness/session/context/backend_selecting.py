"""Defines live backend selection."""

from typing import Protocol

from testSupport.harness.session.context.backend_selection import LiveBackendSelection

"""
solid-name: LiveBackendSelecting
solid-category: abstraction
solid-spec: [SPEC-077]
solid-description: Contract for selecting a named live-session backend and its flow tools.
"""


class LiveBackendSelecting(Protocol):
    def backend(self, name: str) -> LiveBackendSelection: ...
