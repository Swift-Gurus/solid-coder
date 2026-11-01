"""Checks initialization and cleanup through the decorated parser boundary."""

from contextlib import ExitStack
from pathlib import Path
from unittest import TestCase
from unittest.mock import MagicMock, Mock, sentinel

from source.analysis.provenance.session.initializing_swift_inspection_parser import (
    InitializingSwiftInspectionParser,
)
from source.analysis.provenance.session.sourcekit_inspection_session import (
    SourceKitInspectionSession,
)
from source.analysis.provenance.sourcekit_document import SemanticSymbolLookingUp
from source.analysis.provenance.sourcekit_document_factory import (
    SemanticDocumentOpening,
)
from source.analysis.tree_sitter_syntax_parser import SourceSyntaxParsing
from source.repository_source_snapshot import RepositorySourceSnapshot

"""
solid-name: TestInitializingSwiftInspectionParser
solid-category: unit-test
solid-spec: [SPEC-075]
solid-description: Verifies decorated parser initialization, session reuse and cleanup.
"""


class TestInitializingSwiftInspectionParser(TestCase):
    def setUp(self):
        self.root = Path("/project")
        self.snapshot = RepositorySourceSnapshot(
            path=self.root / "New.swift",
            source_identity="/project/New.swift",
            content="struct New {}",
            content_sha256="fixture",
        )
        self.documents = Mock(spec=SemanticDocumentOpening)
        self.context = MagicMock()
        self.document = Mock(spec=SemanticSymbolLookingUp)
        self.context.__enter__.return_value = self.document
        self.documents.open.return_value = self.context
        self.original = Mock(spec=SourceSyntaxParsing)
        self.original.parse.return_value = sentinel.result
        self.scope = ExitStack()
        self.addCleanup(self.scope.close)
        self.session = SourceKitInspectionSession(
            self.documents, self.snapshot, self.root, self.scope
        )
        self.parser = InitializingSwiftInspectionParser(self.original, self.session)

    def test_first_parse_initializes_before_delegating_and_reuses_document(self):
        def delegate(inspection):
            self.context.__enter__.assert_called_once()
            self.session.lookup(7)
            return sentinel.result

        self.original.parse.side_effect = delegate
        self.assertIs(self.parser.parse(sentinel.first), sentinel.result)
        self.assertIs(self.parser.parse(sentinel.second), sentinel.result)
        self.documents.open.assert_called_once_with(self.snapshot, self.root)
        self.assertEqual(self.document.lookup.call_count, 2)
        self.session.return_type(sentinel.reference)
        self.document.return_type.assert_called_once_with(sentinel.reference)
        self.context.__exit__.assert_not_called()
        self.scope.close()
        self.context.__exit__.assert_called_once()

    def test_unused_parser_does_not_initialize(self):
        self.scope.close()
        self.documents.open.assert_not_called()
        self.original.parse.assert_not_called()

    def test_initialization_failure_prevents_delegation(self):
        self.context.__enter__.side_effect = TimeoutError("readiness deadline")
        with self.assertRaisesRegex(TimeoutError, "readiness"):
            self.parser.parse(sentinel.first)
        self.original.parse.assert_not_called()

    def test_delegation_failure_closes_initialized_document_at_batch_exit(self):
        self.original.parse.side_effect = ValueError("parser failed")
        with self.assertRaisesRegex(ValueError, "parser failed"), self.scope:
            self.parser.parse(sentinel.first)
        self.context.__exit__.assert_called_once()
