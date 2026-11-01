"""Checks module membership and compiler-context safeguards on a real package."""

from pathlib import Path
from shutil import copytree, which
from tempfile import TemporaryDirectory
from unittest import TestCase, skipUnless

from harness.serialization.pydantic_model_decoder import PydanticModelDecoder
from health.llama.timer import MonotonicTimer
from process.subprocess.subprocess_adapter import SubprocessAdapter
from process.subprocess.subprocess_json_runner import SubprocessJsonRunner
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
from source.repository_source_snapshot import RepositorySourceSnapshot

"""
solid-name: TestSwiftPackageModuleContext
solid-category: unit-test
solid-spec: [SPEC-075]
solid-description: Verifies prospective source membership and compiler-context safeguards.
"""


@skipUnless(which("swift"), "Requires installed Swift package tooling")
class TestSwiftPackageModuleContext(TestCase):
    def setUp(self):
        temporary = TemporaryDirectory(prefix="semantic-membership-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        fixture = (
            Path(__file__).resolve().parents[7]
            / "testSupport/mcp-server/source/analysis/provenance/fixtures/fixture-1"
        )
        copytree(fixture, self.root, dirs_exist_ok=True)
        self.path = self.root / "Sources/ReviewTarget.swift"
        self.snapshot = RepositorySourceSnapshot(
            path=self.path,
            source_identity=str(self.path),
            content=self.path.read_text(),
            content_sha256="fixture",
        )
        self.path.unlink()
        self.packages = SwiftPackageMetadataParser(
            command=[which("swift")],
            runner=SubprocessJsonRunner(SubprocessAdapter()),
            descriptions=PydanticModelDecoder(SwiftPackageDescription),
            manifests=PydanticModelDecoder(SwiftPackageManifest),
            timer=MonotonicTimer(),
        )
        self.description, self.manifest = self.packages.parse(self.root)
        self.modules = SwiftPackageModuleParser()

    def test_new_source_selects_an_existing_member_of_its_target(self):
        member = self.modules.parse((self.path, (self.description, self.manifest)))
        self.assertEqual(member.source, self.root / "Sources/Support/Store.swift")
        self.assertEqual(member.module_name, "SourceKitFixture")
        self.assertFalse(self.path.exists())

    def test_excluded_source_cannot_borrow_target_settings(self):
        target = self.manifest.targets[0].model_copy(
            update={"exclude": [Path("ReviewTarget.swift")]}
        )
        manifest = self.manifest.model_copy(update={"targets": [target]})
        self.assertIsNone(self.modules.parse((self.path, (self.description, manifest))))

    def test_explicit_source_directory_bounds_membership(self):
        target = self.manifest.targets[0].model_copy(
            update={"sources": [Path("Support")]}
        )
        manifest = self.manifest.model_copy(update={"targets": [target]})
        self.assertIsNone(self.modules.parse((self.path, (self.description, manifest))))
        member = self.modules.parse(
            (self.root / "Sources/Support/New.swift", (self.description, manifest))
        )
        self.assertEqual(member.source, self.root / "Sources/Support/Store.swift")

    def test_ambiguous_target_membership_is_unavailable(self):
        other = self.description.targets[0].model_copy(
            update={"name": "Other", "c99name": "Other"}
        )
        declaration = self.manifest.targets[0].model_copy(update={"name": "Other"})
        description = self.description.model_copy(
            update={"targets": [*self.description.targets, other]}
        )
        manifest = self.manifest.model_copy(
            update={"targets": [*self.manifest.targets, declaration]}
        )
        self.assertIsNone(self.modules.parse((self.path, (description, manifest))))

    def test_target_without_an_existing_member_is_unavailable(self):
        target = self.description.targets[0].model_copy(update={"sources": []})
        description = self.description.model_copy(update={"targets": [target]})
        self.assertIsNone(self.modules.parse((self.path, (description, self.manifest))))
