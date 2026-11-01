"""Source-only fixture staging shared by offline fallback regressions."""

from hashlib import sha256
from pathlib import Path
from shutil import copytree
from unittest.mock import MagicMock, Mock

import pytest
from gate.default_exclusion_checker_factory import DefaultExclusionCheckerFactory
from source.analysis.provenance.sourcekit_document import SemanticSymbolLookingUp
from source.analysis.provenance.sourcekit_document_factory import (
    SemanticDocumentOpening,
)
from source.analysis.provenance.swift_inspection_session_factory import (
    SwiftInspectionSessionFactory,
)
from source.repository_source_snapshot import RepositorySourceSnapshot
from source.resolved_analysis_source import ResolvedAnalysisSource
from source.resolved_source_analyzer_factory import ResolvedSourceAnalyzerFactory

from testSupport.shared.git_fixture.git_working_tree_fixture import (
    GitWorkingTreeFixture,
)

"""
solid-name: RepositoryFallbackProject
solid-category: unit-test
solid-spec: [SPEC-075]
solid-description: Stages a source-only fixture with a configurable semantic provider for composed provenance checks.
"""


class RepositoryFallbackProject:
    def __init__(self, root: Path, source_fixture: Path | None = None) -> None:
        repository = Path(__file__).resolve().parents[5]
        fixtures = (
            repository / "testSupport/integration-tests/hooks/write-gate/fixtures"
        )
        self.root = root.resolve()
        self.path = self.root / "Sources/ReviewTarget.swift"
        self.path.parent.mkdir(parents=True)
        GitWorkingTreeFixture(self.root).initialize()
        copytree(fixtures / "support", self.path.parent / "Support/shared")
        copytree(fixtures / "fixture-1/support", self.path.parent / "Support/fixture")
        source = (source_fixture or fixtures / "fixture-1/fixture-1.swift").read_text()
        self.snapshot = RepositorySourceSnapshot(
            path=self.path,
            source_identity=str(self.path),
            content=source,
            content_sha256=sha256(source.encode()).hexdigest(),
        )
        self.inspections = (
            ResolvedSourceAnalyzerFactory()
            .make()
            .analyze(
                ResolvedAnalysisSource(
                    identity=str(self.path), file_extension=".swift", text=source
                )
            )
            .type_inspections
        )
        self.documents = Mock(spec=SemanticDocumentOpening)
        self.context = MagicMock()
        self.document = Mock(spec=SemanticSymbolLookingUp)
        self.document.lookup.return_value = []
        self.context.__enter__.return_value = self.document
        self.documents.open.return_value = self.context

    def sessions(self, documents=None):
        return SwiftInspectionSessionFactory(
            self.documents if documents is None else documents,
            DefaultExclusionCheckerFactory(),
        )


@pytest.fixture
def repository_project(tmp_path):
    return RepositoryFallbackProject(tmp_path)
