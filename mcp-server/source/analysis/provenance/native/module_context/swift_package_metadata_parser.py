"""Reads typed SwiftPM metadata through the existing subprocess boundary."""

from pathlib import Path

from harness.serialization.structured_model_decoding import StructuredModelDecoding
from health.llama.timer import TimeMeasuring
from process.subprocess.subprocess_error import SubprocessError
from process.subprocess.subprocess_json_running import SubprocessJsonRunning
from source.analysis.provenance.native.module_context.swift_package_description import (
    SwiftPackageDescription,
)
from source.analysis.provenance.native.module_context.swift_package_manifest import (
    SwiftPackageManifest,
)
from source.analysis.tree_sitter_syntax_parser import SourceSyntaxParsing

SwiftPackageMetadata = tuple[SwiftPackageDescription, SwiftPackageManifest]


"""
solid-name: SwiftPackageMetadataParser
solid-category: boundary-adapter
solid-spec: [SPEC-075]
solid-description: Reads compiler-independent package target metadata within a bounded time.
"""


class SwiftPackageMetadataParser(SourceSyntaxParsing[Path, SwiftPackageMetadata]):
    def __init__(
        self,
        command: list[str],
        runner: SubprocessJsonRunning,
        descriptions: StructuredModelDecoding[SwiftPackageDescription],
        manifests: StructuredModelDecoding[SwiftPackageManifest],
        timer: TimeMeasuring,
        timeout_seconds: int = 5,
    ) -> None:
        self._command = command
        self._runner = runner
        self._descriptions = descriptions
        self._manifests = manifests
        self._timer = timer
        self._timeout_seconds = timeout_seconds

    def parse(self, source: Path) -> SwiftPackageMetadata:
        try:
            deadline = self._timer.now() + self._timeout_seconds
            description = self._descriptions.decode(
                self._runner.run(
                    [
                        *self._command,
                        "package",
                        "--package-path",
                        str(source),
                        "describe",
                        "--type",
                        "json",
                    ],
                    timeout=self._timeout_seconds,
                    cwd=str(source),
                ),
                "Swift package description",
            )
            remaining = int(deadline - self._timer.now())
            if remaining <= 0:
                raise TimeoutError("Swift package metadata deadline expired.")
            manifest = self._manifests.decode(
                self._runner.run(
                    [
                        *self._command,
                        "package",
                        "--package-path",
                        str(source),
                        "dump-package",
                    ],
                    timeout=remaining,
                    cwd=str(source),
                ),
                "Swift package manifest",
            )
            if self._timer.now() > deadline:
                raise TimeoutError("Swift package metadata deadline expired.")
            if description.path.resolve() != source.resolve():
                raise ValueError(
                    "Swift package metadata identified a different package root."
                )
            return description, manifest
        except SubprocessError as error:
            raise ValueError(
                f"Swift package metadata is unavailable: {error}"
            ) from error
