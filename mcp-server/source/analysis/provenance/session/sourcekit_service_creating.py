"""Defines construction of a ready-document initializer."""

from __future__ import annotations

from typing import TYPE_CHECKING, Protocol

from source.analysis.provenance.session.sourcekit_document_building import (
    SourceKitDocumentBuilding,
)
from source.analysis.provenance.sourcekit_document import SemanticSymbolLookingUp

if TYPE_CHECKING:
    from source.analysis.provenance.sourcekit_document_factory import (
        SemanticDocumentOpening,
    )


"""
solid-name: SourceKitServiceCreating
solid-category: abstraction
solid-spec: [SPEC-075]
solid-description: Contract for creating semantic document-opening services.
"""


class SourceKitServiceCreating(Protocol):
    def make(
        self, documents: SourceKitDocumentBuilding, timeout_seconds: float
    ) -> SemanticDocumentOpening[SemanticSymbolLookingUp]: ...
