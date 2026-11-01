"""Constructs document query adapters for an active semantic process."""

from contextlib import ExitStack, nullcontext
from pathlib import Path

from harness.serialization.pydantic_model_decoder import PydanticModelDecoder
from harness.serialization.pydantic_type_adapter_decoder import (
    PydanticTypeAdapterDecoder,
)
from health.llama.timer import MonotonicTimer
from process.subprocess.subprocess_adapter import SubprocessAdapter
from process.subprocess.subprocess_json_runner import SubprocessJsonRunner
from pydantic import TypeAdapter
from source.analysis.provenance.bounded_rpc_process_factory import (
    BoundedRpcProcessFactory,
)
from source.analysis.provenance.file_uri_path_parser import FileUriPathParser
from source.analysis.provenance.native.module_context.sourcekit_compiler_context_parser import (
    SourceKitCompilerContextParser,
)
from source.analysis.provenance.native.module_context.sourcekit_compiler_options_parser import (
    SourceKitCompilerOptionsParser,
)
from source.analysis.provenance.native.module_context.swift_package_description import (
    SwiftPackageDescription,
)
from source.analysis.provenance.native.module_context.swift_package_manifest import (
    SwiftPackageManifest,
)
from source.analysis.provenance.native.module_context.swift_package_metadata_parser import (
    SwiftPackageMetadataParser,
)
from source.analysis.provenance.native.module_context.swift_package_module_parser import (
    SwiftPackageModuleParser,
)
from source.analysis.provenance.native.native_sourcekit_document_factory import (
    NativeSourceKitDocumentFactory,
)
from source.analysis.provenance.native.native_sourcekit_return_type_parser import (
    NativeSourceKitReturnTypeParser,
)
from source.analysis.provenance.native.native_sourcekit_session_parser import (
    NativeSourceKitSessionParser,
)
from source.analysis.provenance.native.native_sourcekit_symbol_parser import (
    NativeSourceKitSymbolParser,
)
from source.analysis.provenance.native.sourcekit_compiler_options import (
    SourceKitCompilerOptions,
)
from source.analysis.provenance.native.swift_return_type_reference_parser import (
    SwiftReturnTypeReferenceParser,
)
from source.analysis.provenance.session.recovering_sourcekit_document import (
    RecoveringSourceKitDocument,
)
from source.analysis.provenance.session.sourcekit_document_building import (
    SourceKitDocumentBuilding,
)
from source.analysis.provenance.sourcekit_document import (
    SemanticSymbolLookingUp,
    SourceKitDocument,
)
from source.analysis.provenance.sourcekit_symbol import SourceKitSymbol
from source.analysis.provenance.sourcekit_symbol_resolution_parser import (
    SourceKitSymbolResolutionParser,
)
from source.analysis.provenance.stdio_rpc_channel import RpcExchanging
from source.analysis.provenance.utf16_source_position_resolver import (
    UTF16SourcePositionResolver,
)
from source.repository_source_snapshot import RepositorySourceSnapshot

"""
solid-name: SourceKitQueryDocumentFactory
solid-category: factory
solid-spec: [SPEC-075]
solid-description: Creates semantic document query services.
"""


class SourceKitQueryDocumentFactory(SourceKitDocumentBuilding):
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
    ) -> SemanticSymbolLookingUp:
        swift_command = (
            [str(Path(command[0]).with_name("swift"))]
            if len(command) == 1
            else ["xcrun", "swift"]
        )
        compiler_options = SourceKitCompilerContextParser(
            project_root=project_root,
            options=SourceKitCompilerOptionsParser(
                rpc, PydanticModelDecoder(SourceKitCompilerOptions)
            ),
            packages=SwiftPackageMetadataParser(
                command=swift_command,
                runner=SubprocessJsonRunner(SubprocessAdapter()),
                descriptions=PydanticModelDecoder(SwiftPackageDescription),
                manifests=PydanticModelDecoder(SwiftPackageManifest),
                timer=MonotonicTimer(),
            ),
            modules=SwiftPackageModuleParser(),
        )
        native = NativeSourceKitSessionParser(
            session=NativeSourceKitDocumentFactory(
                command, rpc, processes, artifacts, compiler_options=compiler_options
            ).open(snapshot, project_root),
            scope=native_scope,
        )
        document = SourceKitDocument(
            path=snapshot.path,
            source=snapshot.content,
            rpc=rpc,
            positions=UTF16SourcePositionResolver(),
            decoder=PydanticTypeAdapterDecoder(TypeAdapter(list[SourceKitSymbol])),
            return_types=NativeSourceKitReturnTypeParser(
                session=nullcontext(native),
                scope=native_scope,
                references=SwiftReturnTypeReferenceParser(),
                symbols=SourceKitSymbolResolutionParser(
                    frozenset(), FileUriPathParser()
                ),
            ),
        )
        return RecoveringSourceKitDocument(
            document, NativeSourceKitSymbolParser(native), snapshot.path
        )
