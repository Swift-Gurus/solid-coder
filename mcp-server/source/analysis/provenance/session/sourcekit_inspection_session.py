"""Binds semantic queries to one lazily initialized batch document."""

from contextlib import ExitStack
from pathlib import Path

from source.analysis.provenance.native.source_call_reference import SourceCallReference
from source.analysis.provenance.source_symbol_provenance import SourceSymbolResolution
from source.analysis.provenance.sourcekit_document import SemanticSymbolLookingUp
from source.analysis.provenance.sourcekit_document_factory import (
    SemanticDocumentOpening,
)
from source.analysis.provenance.sourcekit_symbol import SourceKitSymbol
from source.repository_source_snapshot import RepositorySourceSnapshot

"""
solid-name: SourceKitInspectionSession
solid-category: service
solid-spec: [SPEC-075]
solid-description: Retains one initialized semantic document for a batch and forwards its queries.
"""


class SourceKitInspectionSession(SemanticSymbolLookingUp):
    def __init__(
        self,
        documents: SemanticDocumentOpening[SemanticSymbolLookingUp],
        snapshot: RepositorySourceSnapshot,
        project_root: Path,
        scope: ExitStack,
    ) -> None:
        self._documents = documents
        self._snapshot = snapshot
        self._project_root = project_root
        self._scope = scope
        self._document: SemanticSymbolLookingUp | None = None
        self._startup_failure: OSError | None = None

    def ensure_ready(self) -> None:
        if self._startup_failure is not None:
            raise self._startup_failure
        if self._document is None:
            try:
                self._document = self._scope.enter_context(
                    self._documents.open(self._snapshot, self._project_root)
                )
            except OSError as error:
                self._startup_failure = error
                raise

    def lookup(self, offset: int) -> list[SourceKitSymbol]:
        if self._document is None:
            raise ValueError("The semantic inspection session is not initialized.")
        return self._document.lookup(offset)

    def return_type(self, reference: SourceCallReference) -> SourceSymbolResolution:
        if self._document is None:
            raise ValueError("The semantic inspection session is not initialized.")
        return self._document.return_type(reference)
