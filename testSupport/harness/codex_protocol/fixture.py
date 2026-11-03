"""Verifies workflow invocation correctness independently of tool discovery."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from testSupport.harness.codex_protocol.reader_factory import (
    CodexTranscriptReaderFactory,
)
from testSupport.harness.codex_protocol.transcript_records import call, output
from testSupport.harness.live_review.gate.live_workflow_protocol_verification import (
    LiveWorkflowProtocolVerification,
)

_HARNESS = Path(__file__).resolve().parents[3] / "testSupport/harness"
sys.path.insert(0, str(_HARNESS))

from testSupport.harness.session.live_session_result import LiveSessionResult
from testSupport.harness.workflow.preserved_live_workflow_run import (
    PreservedLiveWorkflowRun,
)

"""
solid-name: CodexProtocolFixture
solid-category: unit-test
solid-description: Prepares isolated transcript artifacts and workflow protocol verification for offline Codex contract tests.
"""


class CodexProtocolFixture(unittest.TestCase):
    __test__ = False
    _call = staticmethod(call)
    _output = staticmethod(output)

    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.sessions = self.root / "codex-runtime" / "sessions"
        self.sessions.mkdir(parents=True)
        root = Path(__file__).resolve().parents[3]
        self.fixture = (
            root / "testSupport/flow-engine/rules/srp/fixtures/fixture-1.swift"
        )
        context = SimpleNamespace(
            llm=SimpleNamespace(backend="codex"), FIXTURE=self.fixture, assertions=self
        )
        self.sut = LiveWorkflowProtocolVerification(
            context, CodexTranscriptReaderFactory().make_protocol_reader().read
        )
        self.run = PreservedLiveWorkflowRun(
            session=LiveSessionResult("child", "done", self.root),
            run_directory=self.root / "flow-run",
        )

    def _write_transcript(self, *events: str) -> None:
        source = json.dumps(self.fixture.read_text())
        prompt = (
            '{"timestamp":"2026-10-02T00:00:00Z","type":"response_item",'
            '"payload":{"type":"message","role":"user",'
            f'"content":[{{"type":"input_text","text":{source}}}]}}}}'
        )
        (self.sessions / "rollout.jsonl").write_text("\n".join([prompt, *events]))
