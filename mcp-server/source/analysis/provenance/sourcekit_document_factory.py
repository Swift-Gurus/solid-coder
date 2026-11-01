"""Composes separate initializer and document-construction capabilities."""

from contextlib import AbstractContextManager
from pathlib import Path
from shutil import which
from typing import Protocol, TypeVar

from source.analysis.provenance.session.sourcekit_document_building import (
    SourceKitDocumentBuilding,
)
from source.analysis.provenance.session.sourcekit_initializer_factory import (
    SourceKitInitializerFactory,
)
from source.analysis.provenance.session.sourcekit_query_document_factory import (
    SourceKitQueryDocumentFactory,
)
from source.analysis.provenance.session.sourcekit_service_creating import (
    SourceKitServiceCreating,
)
from source.analysis.provenance.sourcekit_document import SemanticSymbolLookingUp
from source.repository_source_snapshot import RepositorySourceSnapshot

SemanticSession_co = TypeVar("SemanticSession_co", covariant=True)


"""
solid-name: SemanticDocumentOpening
solid-category: abstraction
solid-spec: [SPEC-064]
solid-description: Contract for opening a bounded semantic session on an exact prospective document.
"""


class SemanticDocumentOpening(Protocol[SemanticSession_co]):
    def open(
        self, snapshot: RepositorySourceSnapshot, project_root: Path
    ) -> AbstractContextManager[SemanticSession_co]: ...


"""
solid-name: SourceKitDocumentFactory
solid-category: factory
solid-spec: [SPEC-075]
solid-description: Composes injected initializer and document construction capabilities.
"""


class SourceKitDocumentFactory:
    def __init__(
        self,
        timeout_seconds: float = 30,
        services: SourceKitServiceCreating | None = None,
        documents: SourceKitDocumentBuilding | None = None,
        session: SemanticDocumentOpening[SemanticSymbolLookingUp] | None = None,
    ) -> None:
        services = (
            services if services is not None else SourceKitInitializerFactory(which)
        )
        documents = (
            documents if documents is not None else SourceKitQueryDocumentFactory()
        )
        self._session = (
            session
            if session is not None
            else services.make(documents, timeout_seconds)
        )

    def make(self) -> SemanticDocumentOpening[SemanticSymbolLookingUp]:
        return self._session

    def open(
        self, snapshot: RepositorySourceSnapshot, project_root: Path
    ) -> AbstractContextManager[SemanticSymbolLookingUp]:
        return self._session.open(snapshot, project_root)
