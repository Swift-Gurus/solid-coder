"""Checks recovered provenance and native session reuse on unwritten sources."""

import subprocess
from pathlib import Path
from shutil import copytree, which
from tempfile import TemporaryDirectory
from unittest import TestCase, skipUnless
from unittest.mock import patch

from gate.default_exclusion_checker_factory import DefaultExclusionCheckerFactory
from source.analysis.provenance.native.source_call_reference import SourceCallReference
from source.analysis.provenance.semantic_symbol_kind import SemanticSymbolKind
from source.analysis.provenance.sourcekit_document_factory import (
    SourceKitDocumentFactory,
)
from source.analysis.provenance.swift_inspection_session_factory import (
    SwiftInspectionSessionFactory,
)
from source.repository_source_snapshot import RepositorySourceSnapshot
from source.resolved_analysis_source import ResolvedAnalysisSource
from source.resolved_source_analyzer_factory import ResolvedSourceAnalyzerFactory

"""
solid-name: TestSourceKitComposedWorkspace
solid-category: integration-test
solid-spec: [SPEC-075]
solid-description: Verifies recovered symbols and native session reuse.
"""


@skipUnless(which("sourcekit-lsp") or which("xcrun"), "Requires Swift semantic tooling")
class TestSourceKitComposedWorkspace(TestCase):
    def setUp(self):
        temporary = TemporaryDirectory(prefix="semantic-composed-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.fixtures = (
            Path(__file__).resolve().parents[6]
            / "testSupport/mcp-server/source/analysis/provenance/fixtures"
        )
        copytree(self.fixtures / "fixture-1", self.root, dirs_exist_ok=True)
        self.path = self.root / "Sources/ReviewTarget.swift"
        self.source = self.path.read_text()
        self.path.unlink()

    def test_native_symbols_and_return_contract_share_one_worker(self):
        snapshot = RepositorySourceSnapshot(
            path=self.path,
            source_identity=str(self.path),
            content=self.source,
            content_sha256="fixture",
        )
        with (
            patch(
                "source.analysis.provenance.bounded_rpc_process_factory.subprocess.Popen",
                wraps=subprocess.Popen,
            ) as spawned,
            SourceKitDocumentFactory().make().open(snapshot, self.root) as document,
        ):
            contract = document.lookup(self.source.encode().index(b"Store)"))[0]
            offset = self.source.encode().index(b"load()")
            method = document.lookup(offset)[0]
            result = document.return_type(
                SourceCallReference(offset=offset, symbol_id=method.symbol_id)
            )
            self.assertEqual(contract.kind, SemanticSymbolKind.INTERFACE)
            self.assertEqual(method.kind, SemanticSymbolKind.METHOD)
            self.assertEqual(
                str(contract.declaration_uri),
                (self.root / "Sources/Support/Store.swift").as_uri(),
            )
            self.assertEqual(result.kind, "sdk")
            self.assertFalse(self.path.exists())
        native_commands = [
            record.args[0]
            for record in spawned.call_args_list
            if any(Path(argument).name == "server.py" for argument in record.args[0])
        ]
        self.assertEqual(len(native_commands), 1)

    def test_decorated_parser_verifies_recovered_contract_and_ownership(self):
        source = (self.fixtures / "fixture-2.swift").read_text()
        snapshot = RepositorySourceSnapshot(
            path=self.path,
            source_identity=str(self.path),
            content=source,
            content_sha256="fixture",
        )
        analysis = (
            ResolvedSourceAnalyzerFactory()
            .make()
            .analyze(
                ResolvedAnalysisSource(
                    identity=str(self.path), file_extension=".swift", text=source
                )
            )
        )
        sessions = SwiftInspectionSessionFactory(
            SourceKitDocumentFactory().make(), DefaultExclusionCheckerFactory()
        )
        with sessions.open(snapshot, self.root) as parser:
            facts = [
                parser.parse(inspection) for inspection in analysis.type_inspections
            ]
        self.assertEqual(len(facts), 1)
        self.assertTrue(facts[0].verified, facts[0].limitations)
        self.assertEqual(facts[0].value.ownership, "developer")
        self.assertEqual(facts[0].contract.ownership, "developer")
        self.assertEqual(
            facts[0].contract.declaration_path,
            self.root / "Sources/Support/Store.swift",
        )
        self.assertFalse(self.path.exists())
