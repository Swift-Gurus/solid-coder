"""Assembles the shared Codex transcript interpretation graph."""

import json

from pydantic import TypeAdapter, ValidationError

from testSupport.harness.codex.transcript.codex_health_review_transcript_reader import (
    CodexHealthReviewTranscriptReader,
)
from testSupport.harness.codex.transcript.codex_review_stage_boundary_reader import (
    CodexReviewStageBoundaryReader,
)
from testSupport.harness.codex.transcript.codex_review_stage_evidence_reader import (
    CodexReviewStageEvidenceReader,
)
from testSupport.harness.codex.transcript.codex_token_usage_window_selector import (
    CodexTokenUsageWindowSelector,
)
from testSupport.harness.codex.transcript.codex_transcript_prompt_event import (
    CodexTranscriptPromptEvent,
)
from testSupport.harness.codex.transcript.codex_transcript_timestamped_token_event import (
    CodexTranscriptTimestampedTokenEvent,
)
from testSupport.harness.codex_protocol.completion_builder import (
    CodexToolCompletionBuilder,
)
from testSupport.harness.codex_protocol.completion_parser import (
    CodexToolCompletionParser,
)
from testSupport.harness.codex_protocol.event_collector import (
    CodexTranscriptEventCollector,
)
from testSupport.harness.codex_protocol.failure_classifier import (
    CodexToolFailureClassifier,
)
from testSupport.harness.codex_protocol.javascript_arguments_parser import (
    JavaScriptArgumentsParser,
)
from testSupport.harness.codex_protocol.line_decoder import CodexTranscriptLineDecoder
from testSupport.harness.codex_protocol.mcp_result import CodexMcpResult
from testSupport.harness.codex_protocol.output_text import CodexOutputText
from testSupport.harness.codex_protocol.reader import CodexProtocolReader
from testSupport.harness.codex_protocol.reader_components import (
    CodexTranscriptReaderComponents,
)
from testSupport.harness.codex_protocol.response_normalizer import (
    CodexToolResponseNormalizer,
)
from testSupport.harness.codex_protocol.tool_call_event import CodexToolCallEvent
from testSupport.harness.codex_protocol.tool_output_event import CodexToolOutputEvent

"""
solid-name: CodexTranscriptReaderFactory
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Assembles shared Codex transcript interpretation capabilities.
"""


class CodexTranscriptReaderFactory:
    def make_health_reader(self) -> CodexHealthReviewTranscriptReader:
        components = self._components()
        return CodexHealthReviewTranscriptReader(
            components.parser.parse,
            components.failures.failed,
            JavaScriptArgumentsParser().parse,
        )

    def make_completion_parser(self) -> CodexToolCompletionParser:
        return self._components().parser

    def make_failure_classifier(self) -> CodexToolFailureClassifier:
        return self._components().failures

    def make_protocol_reader(self) -> CodexProtocolReader:
        return self._components().protocol

    def make_stage_reader(self) -> CodexReviewStageEvidenceReader:
        return self._components().stage

    def _components(self) -> CodexTranscriptReaderComponents:
        normalizer = CodexToolResponseNormalizer(
            CodexMcpResult.model_validate_json,
            TypeAdapter(list[CodexOutputText]).validate_json,
            (ValidationError,),
        )
        builder = CodexToolCompletionBuilder(normalizer.normalize)
        parser = CodexToolCompletionParser(builder.complete)
        failures = CodexToolFailureClassifier(
            json.JSONDecoder().raw_decode, (json.JSONDecodeError,)
        )
        prompts = CodexTranscriptLineDecoder(
            CodexTranscriptPromptEvent.model_validate_json
        )
        collector = CodexTranscriptEventCollector(
            CodexTranscriptLineDecoder(CodexToolCallEvent.model_validate_json).decode,
            CodexTranscriptLineDecoder(CodexToolOutputEvent.model_validate_json).decode,
            prompts.decode,
            CodexTranscriptLineDecoder(
                CodexTranscriptTimestampedTokenEvent.model_validate_json
            ).decode,
        )
        boundaries = CodexReviewStageBoundaryReader(
            prompts.decode, parser.parse, failures.failed
        )
        stage = CodexReviewStageEvidenceReader(
            collector.collect, boundaries.locate, CodexTokenUsageWindowSelector().select
        )
        protocol = CodexProtocolReader(
            collector.collect,
            builder.complete,
            failures.failed,
            normalizer.normalize,
            stage.startup,
        )
        return CodexTranscriptReaderComponents(
            parser=parser, failures=failures, protocol=protocol, stage=stage
        )
