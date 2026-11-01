"""Establishes a ready semantic document within a bounded process lifetime."""

from collections.abc import Callable, Iterator
from contextlib import ExitStack, contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

from harness.serialization.structured_model_decoding import StructuredModelDecoding
from source.analysis.provenance.bounded_rpc_process_factory import (
    BoundedRpcProcessFactory,
)
from source.analysis.provenance.session.parameters.sourcekit_did_open_parameters import (
    SourceKitDidOpenParameters,
)
from source.analysis.provenance.session.parameters.sourcekit_initialize_parameters import (
    SourceKitInitializeParameters,
)
from source.analysis.provenance.session.parameters.sourcekit_synchronize_parameters import (
    SourceKitSynchronizeParameters,
)
from source.analysis.provenance.session.parameters.sourcekit_text_document_item import (
    SourceKitTextDocumentItem,
)
from source.analysis.provenance.sourcekit_document import SemanticSymbolLookingUp
from source.analysis.provenance.sourcekit_initialization import SourceKitInitialization
from source.analysis.provenance.stdio_rpc_channel import RpcExchanging
from source.repository_source_snapshot import RepositorySourceSnapshot

DocumentConstruction = Callable[
    [RepositorySourceSnapshot, Path, RpcExchanging, Path, ExitStack],
    SemanticSymbolLookingUp,
]


"""
solid-name: SourceKitServiceInitializer
solid-category: service
solid-spec: [SPEC-075]
solid-description: Establishes a buffer-open semantic session after bounded build-system synchronization.
"""


class SourceKitServiceInitializer:
    def __init__(
        self,
        command: list[str],
        processes: BoundedRpcProcessFactory,
        initialization: StructuredModelDecoding[SourceKitInitialization],
        documents: DocumentConstruction,
    ) -> None:
        self._command = command
        self._processes = processes
        self._initialization = initialization
        self._documents = documents

    @contextmanager
    def open(
        self, snapshot: RepositorySourceSnapshot, project_root: Path
    ) -> Iterator[SemanticSymbolLookingUp]:
        if not self._command:
            raise FileNotFoundError("Swift semantic tooling is unavailable.")
        with TemporaryDirectory(prefix="solid-coder-semantic-") as directory:
            artifacts = Path(directory)
            with self._processes.open(
                [
                    *self._command,
                    "--default-workspace-type",
                    "compilationDatabase",
                    "--scratch-path",
                    str(artifacts / "build"),
                    "--generated-files-path",
                    str(artifacts / "generated"),
                    "--experimental-feature",
                    "sourcekit-options-request",
                    "--experimental-feature",
                    "synchronize-for-build-system-updates",
                ],
                project_root,
                artifacts / "stderr.log",
            ) as rpc:
                self._initialization.decode(
                    rpc.request(
                        "initialize",
                        SourceKitInitializeParameters(
                            root_uri=project_root.as_uri()
                        ).model_dump(mode="json", by_alias=True),
                    ),
                    "semantic initialization",
                )
                rpc.notify("initialized", {})
                rpc.notify(
                    "textDocument/didOpen",
                    SourceKitDidOpenParameters(
                        text_document=SourceKitTextDocumentItem(
                            uri=snapshot.path.as_uri(), text=snapshot.content
                        )
                    ).model_dump(mode="json", by_alias=True),
                )
                rpc.request(
                    "workspace/synchronize",
                    SourceKitSynchronizeParameters().model_dump(
                        mode="json", by_alias=True
                    ),
                )
                with ExitStack() as native_scope:
                    yield self._documents(
                        snapshot, project_root, rpc, artifacts, native_scope
                    )
