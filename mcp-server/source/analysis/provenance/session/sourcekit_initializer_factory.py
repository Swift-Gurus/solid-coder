"""Constructs the runtime initializer and its bounded process dependencies."""

from __future__ import annotations

from collections.abc import Callable
from functools import partial
from typing import TYPE_CHECKING

from harness.serialization.pydantic_model_decoder import PydanticModelDecoder
from source.analysis.provenance.bounded_rpc_process_factory import (
    BoundedRpcProcessFactory,
)
from source.analysis.provenance.session.sourcekit_document_building import (
    SourceKitDocumentBuilding,
)
from source.analysis.provenance.session.sourcekit_service_creating import (
    SourceKitServiceCreating,
)
from source.analysis.provenance.session.sourcekit_service_initializer import (
    SourceKitServiceInitializer,
)
from source.analysis.provenance.sourcekit_document import SemanticSymbolLookingUp
from source.analysis.provenance.sourcekit_initialization import SourceKitInitialization

if TYPE_CHECKING:
    from source.analysis.provenance.sourcekit_document_factory import (
        SemanticDocumentOpening,
    )


"""
solid-name: SourceKitInitializerFactory
solid-category: factory
solid-spec: [SPEC-075]
solid-description: Creates ready semantic document initializers for Swift analysis.
"""


class SourceKitInitializerFactory(SourceKitServiceCreating):
    def __init__(self, tools: Callable[[str], str | None]) -> None:
        self._tools = tools

    def make(
        self, documents: SourceKitDocumentBuilding, timeout_seconds: float
    ) -> SemanticDocumentOpening[SemanticSymbolLookingUp]:
        executable = self._tools("sourcekit-lsp")
        command = (
            [executable]
            if executable is not None
            else ["xcrun", "sourcekit-lsp"]
            if self._tools("xcrun") is not None
            else []
        )
        processes = BoundedRpcProcessFactory(timeout_seconds)
        return SourceKitServiceInitializer(
            command=command,
            processes=processes,
            initialization=PydanticModelDecoder(SourceKitInitialization),
            documents=partial(documents.create, command=command, processes=processes),
        )
