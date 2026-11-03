"""Carries the assembled transcript interpretation capabilities."""

from dataclasses import dataclass

from testSupport.harness.codex.transcript.codex_review_stage_evidence_reader import (
    CodexReviewStageEvidenceReader,
)
from testSupport.harness.codex_protocol.completion_parser import (
    CodexToolCompletionParser,
)
from testSupport.harness.codex_protocol.failure_classifier import (
    CodexToolFailureClassifier,
)
from testSupport.harness.codex_protocol.reader import CodexProtocolReader

"""
solid-name: CodexTranscriptReaderComponents
solid-category: model
solid-spec: [SPEC-077]
solid-description: Groups the assembled transcript parsing, failure and evidence capabilities.
"""


@dataclass(frozen=True)
class CodexTranscriptReaderComponents:
    parser: CodexToolCompletionParser
    failures: CodexToolFailureClassifier
    protocol: CodexProtocolReader
    stage: CodexReviewStageEvidenceReader
