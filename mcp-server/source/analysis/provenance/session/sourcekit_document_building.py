"""Defines construction of document queries for an active semantic process."""

from contextlib import ExitStack
from pathlib import Path
from typing import Protocol

from source.analysis.provenance.bounded_rpc_process_factory import (
    BoundedRpcProcessFactory,
)
from source.analysis.provenance.sourcekit_document import SemanticSymbolLookingUp
from source.analysis.provenance.stdio_rpc_channel import RpcExchanging
from source.repository_source_snapshot import RepositorySourceSnapshot

"""
solid-name: SourceKitDocumentBuilding
solid-category: abstraction
solid-spec: [SPEC-075]
solid-description: Contract for constructing semantic query adapters from an active process.
"""


class SourceKitDocumentBuilding(Protocol):
    def create(
        self,
        snapshot: RepositorySourceSnapshot,
        project_root: Path,
        rpc: RpcExchanging,
        artifacts: Path,
        native_scope: ExitStack,
        *,
        command: list[str],
        processes: BoundedRpcProcessFactory,
    ) -> SemanticSymbolLookingUp: ...
