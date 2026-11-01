"""Recovers real compiler options for a supported new Swift package source."""

from pathlib import Path

from source.analysis.provenance.native.module_context.swift_package_metadata_parser import (
    SwiftPackageMetadata,
)
from source.analysis.provenance.native.module_context.swift_package_module_member import (
    SwiftPackageModuleMember,
)
from source.analysis.provenance.native.sourcekit_compiler_options import (
    SourceKitCompilerOptions,
)
from source.analysis.tree_sitter_syntax_parser import SourceSyntaxParsing
from source.repository_source_snapshot import RepositorySourceSnapshot

"""
solid-name: SourceKitCompilerContextParser
solid-category: service
solid-spec: [SPEC-075]
solid-description: Resolves compiler context for supported prospective Swift sources.
"""


class SourceKitCompilerContextParser(
    SourceSyntaxParsing[RepositorySourceSnapshot, SourceKitCompilerOptions]
):
    def __init__(
        self,
        project_root: Path,
        options: SourceSyntaxParsing[Path, SourceKitCompilerOptions],
        packages: SourceSyntaxParsing[Path, SwiftPackageMetadata],
        modules: SourceSyntaxParsing[
            tuple[Path, SwiftPackageMetadata], SwiftPackageModuleMember | None
        ],
    ) -> None:
        self._project_root = project_root.resolve()
        self._options = options
        self._packages = packages
        self._modules = modules

    def parse(self, source: RepositorySourceSnapshot) -> SourceKitCompilerOptions:
        primary = self._options.parse(source.path)
        if primary.kind == "normal" or source.path.exists():
            return primary
        package_root = next(
            (
                directory
                for directory in source.path.resolve().parents
                if directory.is_relative_to(self._project_root)
                and (directory / "Package.swift").is_file()
            ),
            None,
        )
        if package_root is None:
            return primary
        member = self._modules.parse((source.path, self._packages.parse(package_root)))
        if member is None:
            raise ValueError(
                "The prospective source has no single supported Swift package target."
            )
        options = self._options.parse(member.source)
        arguments = options.compiler_arguments
        module_flag = (
            arguments.index("-module-name") if "-module-name" in arguments else -1
        )
        if (
            options.kind != "normal"
            or str(member.source) not in arguments
            or module_flag < 0
            or module_flag + 1 >= len(arguments)
            or arguments[module_flag + 1] != member.module_name
        ):
            raise ValueError(
                "The semantic service did not confirm the selected target compiler context."
            )
        return options.model_copy(
            update={
                "compiler_arguments": [
                    *arguments,
                    *([] if str(source.path) in arguments else [str(source.path)]),
                ],
            }
        )
