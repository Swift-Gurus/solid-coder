"""Checks typed wire payloads and readiness failure cleanup."""

from pathlib import Path
from unittest import TestCase
from unittest.mock import MagicMock, Mock, call

from harness.flow.flow_validation_error import FlowValidationError
from harness.serialization.pydantic_model_decoder import PydanticModelDecoder
from source.analysis.provenance.bounded_rpc_process_factory import (
    BoundedRpcProcessFactory,
)
from source.analysis.provenance.session.sourcekit_service_initializer import (
    SourceKitServiceInitializer,
)
from source.analysis.provenance.sourcekit_document import SemanticSymbolLookingUp
from source.analysis.provenance.sourcekit_initialization import SourceKitInitialization
from source.analysis.provenance.stdio_rpc_channel import RpcExchanging
from source.repository_source_snapshot import RepositorySourceSnapshot

"""
solid-name: TestSourceKitServiceInitializer
solid-category: unit-test
solid-spec: [SPEC-075]
solid-description: Verifies typed readiness messages, failure isolation and process cleanup.
"""


class TestSourceKitServiceInitializer(TestCase):
    def setUp(self):
        self.root = Path("/project")
        self.snapshot = RepositorySourceSnapshot(
            path=self.root / "New.swift",
            source_identity="/project/New.swift",
            content="struct New {}",
            content_sha256="fixture",
        )
        self.rpc = Mock(spec=RpcExchanging)
        self.rpc.request.side_effect = [
            {"capabilities": {"positionEncoding": "utf-16"}},
            None,
        ]
        self.context = MagicMock()
        self.context.__enter__.return_value = self.rpc
        self.processes = Mock(spec=BoundedRpcProcessFactory)
        self.processes.open.return_value = self.context
        self.documents = Mock(return_value=Mock(spec=SemanticSymbolLookingUp))
        self.initializer = SourceKitServiceInitializer(
            command=["sourcekit-lsp"],
            processes=self.processes,
            initialization=PydanticModelDecoder(SourceKitInitialization),
            documents=self.documents,
        )

    def test_document_is_constructed_after_typed_readiness_messages(self):
        def construct(snapshot, root, rpc, artifacts, scope):
            self.assertEqual(snapshot, self.snapshot)
            self.assertEqual(root, self.root)
            self.assertIs(rpc, self.rpc)
            self.assertEqual(
                rpc.mock_calls,
                [
                    call.request(
                        "initialize",
                        {
                            "rootUri": "file:///project",
                            "processId": None,
                            "capabilities": {
                                "general": {"positionEncodings": ["utf-16"]}
                            },
                            "initializationOptions": {"backgroundIndexing": False},
                        },
                    ),
                    call.notify("initialized", {}),
                    call.notify(
                        "textDocument/didOpen",
                        {
                            "textDocument": {
                                "uri": "file:///project/New.swift",
                                "text": "struct New {}",
                                "languageId": "swift",
                                "version": 1,
                            }
                        },
                    ),
                    call.request("workspace/synchronize", {"buildServerUpdates": True}),
                ],
            )
            self.assertTrue(artifacts.is_dir())
            return self.documents.return_value

        self.documents.side_effect = construct
        with self.initializer.open(self.snapshot, self.root) as document:
            self.assertIs(document, self.documents.return_value)
            artifacts = self.documents.call_args.args[3]
            self.context.__exit__.assert_not_called()
        self.context.__exit__.assert_called_once()
        self.assertFalse(artifacts.exists())

    def test_synchronization_failure_prevents_document_construction_and_closes_process(
        self,
    ):
        self.rpc.request.side_effect = [
            {"capabilities": {"positionEncoding": "utf-16"}},
            TimeoutError("synchronization deadline"),
        ]
        with (
            self.assertRaisesRegex(TimeoutError, "synchronization"),
            self.initializer.open(self.snapshot, self.root),
        ):
            self.fail("An unready document must not be yielded.")
        self.documents.assert_not_called()
        self.context.__exit__.assert_called_once()

    def test_unsupported_encoding_prevents_open_and_closes_process(self):
        self.rpc.request.side_effect = [{"capabilities": {"positionEncoding": "utf-8"}}]
        with (
            self.assertRaises(FlowValidationError),
            self.initializer.open(self.snapshot, self.root),
        ):
            self.fail("An unsupported encoding must not be accepted.")
        self.rpc.notify.assert_not_called()
        self.documents.assert_not_called()
        self.context.__exit__.assert_called_once()
