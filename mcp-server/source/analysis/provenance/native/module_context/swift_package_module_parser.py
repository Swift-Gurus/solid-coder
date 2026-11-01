"""Selects module membership without broadening declared source boundaries."""

from pathlib import Path

from source.analysis.provenance.native.module_context.swift_package_metadata_parser import (
    SwiftPackageMetadata,
)
from source.analysis.provenance.native.module_context.swift_package_module_member import (
    SwiftPackageModuleMember,
)
from source.analysis.tree_sitter_syntax_parser import SourceSyntaxParsing

"""
solid-name: SwiftPackageModuleParser
solid-category: parser
solid-spec: [SPEC-075]
solid-description: Selects one supported Swift module for a prospective source.
"""


class SwiftPackageModuleParser(
    SourceSyntaxParsing[
        tuple[Path, SwiftPackageMetadata], SwiftPackageModuleMember | None
    ]
):
    def parse(
        self, source: tuple[Path, SwiftPackageMetadata]
    ) -> SwiftPackageModuleMember | None:
        prospective, (description, manifest) = source
        prospective = prospective.resolve()
        package_root = description.path.resolve()
        if (
            prospective.suffix != ".swift"
            or prospective == package_root / "Package.swift"
        ):
            return None
        candidates: list[SwiftPackageModuleMember | None] = []
        declarations = {target.name: target for target in manifest.targets}
        for target in description.targets:
            declaration = declarations.get(target.name)
            target_root = (package_root / target.path).resolve()
            if (
                target.module_type != "SwiftTarget"
                or declaration is None
                or declaration.type not in {"regular", "executable", "test"}
                or declaration.resources
                or declaration.plugins
                or not target_root.is_relative_to(package_root)
                or not prospective.is_relative_to(target_root)
            ):
                continue
            if any(
                prospective.is_relative_to((target_root / excluded).resolve())
                for excluded in declaration.exclude
            ):
                continue
            if declaration.sources is not None and not any(
                prospective == (target_root / selected).resolve()
                or (
                    (target_root / selected).is_dir()
                    and prospective.is_relative_to((target_root / selected).resolve())
                )
                for selected in declaration.sources
            ):
                continue
            members = [
                (target_root / member).resolve()
                for member in target.sources
                if member.suffix == ".swift"
                and (target_root / member).resolve().is_relative_to(target_root)
                and (target_root / member).is_file()
            ]
            candidates.append(
                SwiftPackageModuleMember(source=members[0], module_name=target.c99name)
                if members
                else None
            )
        return candidates[0] if len(candidates) == 1 else None
