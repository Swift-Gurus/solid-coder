"""Exercises cross-file resolution through the production semantic client."""

import subprocess
from pathlib import Path
from shutil import copytree, which
from tempfile import TemporaryDirectory
from unittest import TestCase, skipUnless

from source.analysis.provenance.sourcekit_document_factory import (
    SourceKitDocumentFactory,
)
from source.repository_source_snapshot import RepositorySourceSnapshot

_PACKAGE_FIXTURE = (
    Path(__file__).resolve().parents[4]
    / "testSupport/mcp-server/source/analysis/provenance/fixtures/fixture-1"
)


"""
solid-name: TestSourceKitWorkspaceResolution
solid-category: unit-test
solid-description: Verifies cross-file symbol resolution for cold workspaces and prospective source files.
"""


@skipUnless(
    which("xcrun") or which("sourcekit-lsp"),
    "Requires installed Swift semantic tooling",
)
class TestSourceKitWorkspaceResolution(TestCase):
    def setUp(self):
        temporary = TemporaryDirectory(prefix="semantic-workspace-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        copytree(_PACKAGE_FIXTURE, self.root, dirs_exist_ok=True)
        self.path = self.root / "Sources/ReviewTarget.swift"
        self.source = self.path.read_text()
        self.snapshot = RepositorySourceSnapshot(
            path=self.path,
            source_identity=str(self.path),
            content=self.source,
            content_sha256="fixture",
        )
        self.factory = SourceKitDocumentFactory().make()

    def test_cold_workspace_resolves_cross_file_symbols_without_prebuilding(self):
        self.assertFalse((self.root / ".build").exists())

        with self.factory.open(self.snapshot, self.root) as document:
            symbols = [
                symbol
                for token in (b"Store)", b"load()")
                for symbol in document.lookup(self.source.encode().index(token))
            ]

        self.assertEqual(
            [symbol.name for symbol in symbols],
            ["Store", "load()"],
            "A cold Swift package must resolve its cross-file contract and member",
        )
        self.assertEqual(
            [str(symbol.declaration_uri) for symbol in symbols],
            [(self.root / "Sources/Support/Store.swift").as_uri()] * 2,
        )

    def test_new_unwritten_file_resolves_symbols_from_nested_support(self):
        command = ["xcrun", "swift"] if which("xcrun") else ["swift"]
        built = subprocess.run(
            [*command, "build", "--package-path", str(self.root)],
            capture_output=True,
            text=True,
            timeout=90,
            check=False,
        )
        self.assertEqual(built.returncode, 0, built.stdout + built.stderr)
        self.path.unlink()

        with self.factory.open(self.snapshot, self.root) as document:
            symbols = [
                symbol
                for token in (b"Store)", b"load()")
                for symbol in document.lookup(self.source.encode().index(token))
            ]
            self.assertFalse(
                self.path.exists(),
                "Semantic resolution must preserve the unwritten buffer",
            )

        self.assertFalse(self.path.exists())
        self.assertEqual(
            [symbol.name for symbol in symbols],
            ["Store", "load()"],
            "A new prospective source must resolve its package's existing declarations",
        )
        self.assertEqual(
            [str(symbol.declaration_uri) for symbol in symbols],
            [(self.root / "Sources/Support/Store.swift").as_uri()] * 2,
        )
