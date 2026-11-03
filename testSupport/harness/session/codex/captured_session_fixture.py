"""Stages captured session output and checks its durable preservation."""

import unittest
from pathlib import Path
from unittest.mock import Mock

from testSupport.harness.review_comparison.review_comparison_stage_evidence import (
    ReviewComparisonStageEvidence,
)
from testSupport.harness.session.live_session_request import LiveSessionRequest
from testSupport.harness.session.live_session_result import LiveSessionResult
from testSupport.harness.session.live_session_running import LiveSessionRunning

"""
solid-name: CodexCapturedSessionFixture
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Stages captured session output and verifies durable runtime preservation in offline tests.
"""


class CodexCapturedSessionFixture:
    def __init__(
        self,
        runner: LiveSessionRunning,
        request: LiveSessionRequest,
        home: Path,
        artifacts: Path,
        execute: Mock,
        create_artifacts: Mock,
        assertions: unittest.TestCase,
    ) -> None:
        self._runner = runner
        self._request = request
        self._home = home
        self._artifacts = artifacts
        self._execute = execute
        self._create_artifacts = create_artifacts
        self._assertions = assertions

    def run(
        self, event_stream: str, final_output: str, read_evidence: bool = False
    ) -> LiveSessionResult | ReviewComparisonStageEvidence:
        sessions = self._home / "sessions"
        sessions.mkdir()
        (sessions / "rollout.jsonl").write_text(
            event_stream + '{"type":"event_msg","payload":{"type":"token_count","info":'
            '{"total_token_usage":{"input_tokens":10,"cached_input_tokens":4,'
            '"cache_write_input_tokens":0,"output_tokens":2,'
            '"reasoning_output_tokens":1,"total_tokens":12}}}}\n',
            encoding="utf-8",
        )
        (self._home / "state_test.sqlite").write_text("state", encoding="utf-8")
        (self._artifacts / "last-message.txt").write_text(
            final_output, encoding="utf-8"
        )
        self._execute.return_value = event_stream
        result = self._runner.run(self._request)
        self._create_artifacts.assert_called_once_with(
            Path("/plugin"), "codex", self._request.artifact_scope
        )
        self._assertions.assertEqual(result.artifact_directory, self._artifacts)
        self._assertions.assertTrue(
            (self._artifacts / "codex-runtime/sessions/rollout.jsonl").exists()
        )
        self._assertions.assertTrue(
            (self._artifacts / "codex-runtime/state_test.sqlite").exists()
        )
        if read_evidence:
            return ReviewComparisonStageEvidence.model_validate_json(
                (self._artifacts / "full-run-evidence.json").read_text(encoding="utf-8")
            )
        return result
