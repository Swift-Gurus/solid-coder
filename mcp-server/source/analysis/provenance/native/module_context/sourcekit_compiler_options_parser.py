"""Decodes compiler options supplied by the active semantic provider."""

from pathlib import Path

from harness.serialization.structured_model_decoding import StructuredModelDecoding
from source.analysis.provenance.native.sourcekit_compiler_options import (
    SourceKitCompilerOptions,
)
from source.analysis.provenance.session.parameters.sourcekit_document_identifier import (
    SourceKitDocumentIdentifier,
)
from source.analysis.provenance.session.parameters.sourcekit_options_parameters import (
    SourceKitOptionsParameters,
)
from source.analysis.provenance.stdio_rpc_channel import RpcExchanging
from source.analysis.tree_sitter_syntax_parser import SourceSyntaxParsing

"""
solid-name: SourceKitCompilerOptionsParser
solid-category: boundary-adapter
solid-spec: [SPEC-075]
solid-description: Reads typed compiler options for a semantic document.
"""


class SourceKitCompilerOptionsParser(
    SourceSyntaxParsing[Path, SourceKitCompilerOptions]
):
    def __init__(
        self,
        rpc: RpcExchanging,
        decoder: StructuredModelDecoding[SourceKitCompilerOptions],
    ) -> None:
        self._rpc = rpc
        self._decoder = decoder

    def parse(self, source: Path) -> SourceKitCompilerOptions:
        return self._decoder.decode(
            self._rpc.request(
                "workspace/_sourceKitOptions",
                SourceKitOptionsParameters(
                    text_document=SourceKitDocumentIdentifier(uri=source.as_uri())
                ).model_dump(mode="json", by_alias=True),
            ),
            "semantic compiler settings",
        )
