"""Checks that compiler-context recovery cannot promote unconfirmed settings."""

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock, sentinel

from source.analysis.provenance.native.module_context.sourcekit_compiler_context_parser import (
    SourceKitCompilerContextParser,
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
solid-name: TestSourceKitCompilerContextParser
solid-category: unit-test
solid-spec: [SPEC-075]
solid-description: Verifies evidence requirements for prospective-source compiler settings.
"""


class TestSourceKitCompilerContextParser(TestCase):
    def setUp(self):
        temporary = TemporaryDirectory(prefix="semantic-settings-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        (self.root / "Package.swift").touch()
        self.snapshot = RepositorySourceSnapshot(
            path=self.root / "New.swift",
            source_identity="new",
            content="",
            content_sha256="fixture",
        )
        self.member = SwiftPackageModuleMember(
            source=self.root / "Member.swift", module_name="Fixture"
        )
        self.options = Mock(spec=SourceSyntaxParsing)
        self.packages = Mock(spec=SourceSyntaxParsing)
        self.packages.parse.return_value = sentinel.metadata
        self.modules = Mock(spec=SourceSyntaxParsing)
        self.modules.parse.return_value = self.member
        self.primary = SourceKitCompilerOptions(
            kind="fallback", compiler_arguments=[str(self.snapshot.path)]
        )
        self.parser = SourceKitCompilerContextParser(
            self.root, self.options, self.packages, self.modules
        )

    def test_settings_for_another_module_are_not_accepted(self):
        self.options.parse.side_effect = [
            self.primary,
            SourceKitCompilerOptions(
                kind="normal",
                compiler_arguments=["-module-name", "Other", str(self.member.source)],
            ),
        ]
        with self.assertRaisesRegex(ValueError, "did not confirm"):
            self.parser.parse(self.snapshot)

    def test_fallback_member_settings_are_not_promoted_to_module_context(self):
        self.options.parse.side_effect = [
            self.primary,
            SourceKitCompilerOptions(
                kind="fallback",
                compiler_arguments=["-module-name", "Fixture", str(self.member.source)],
            ),
        ]
        with self.assertRaisesRegex(ValueError, "did not confirm"):
            self.parser.parse(self.snapshot)

    def test_confirmed_module_options_add_only_the_prospective_source(self):
        arguments = ["-module-name", "Fixture", str(self.member.source)]
        self.options.parse.side_effect = [
            self.primary,
            SourceKitCompilerOptions(kind="normal", compiler_arguments=arguments),
        ]
        result = self.parser.parse(self.snapshot)
        self.assertEqual(
            result.compiler_arguments, [*arguments, str(self.snapshot.path)]
        )
        self.assertFalse(self.snapshot.path.exists())
        self.modules.parse.assert_called_once_with(
            (self.snapshot.path, sentinel.metadata)
        )
