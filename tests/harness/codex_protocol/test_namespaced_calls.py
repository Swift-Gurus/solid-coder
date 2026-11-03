"""Checks native namespaced workflow calls against the existing typed readers."""

from pathlib import Path

from testSupport.harness.codex_protocol.javascript_arguments_parser import (
    JavaScriptArgumentsParser,
)
from testSupport.harness.codex_protocol.reader_factory import (
    CodexTranscriptReaderFactory,
)

_TRANSCRIPT = (
    Path(__file__).resolve().parents[3]
    / "testSupport/harness/codex_protocol/fixtures/fixture-1.jsonl"
)

"""
solid-name: test_native_namespace_identifies_only_the_workflow_call
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Verifies direct workflow responses are identified by namespace and correlated without consuming an unrelated server response.
"""


def test_native_namespace_identifies_only_the_workflow_call():
    evidence = CodexTranscriptReaderFactory().make_protocol_reader().read(_TRANSCRIPT)
    assert evidence.flow_next_attempts == 1
    assert evidence.successful_flow_next_call_ids == ["next"]
    assert "Flow complete." in evidence.flow_outputs
    assert "UNRELATED_RESPONSE" not in evidence.flow_outputs
    assert evidence.unanswered_call_ids == []


"""
solid-name: test_native_completion_preserves_arguments_and_text_blocks
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Verifies the existing completion parser can preserve native continuation arguments and unwrapped MCP text blocks.
"""


def test_native_completion_preserves_arguments_and_text_blocks():
    parser = CodexTranscriptReaderFactory().make_completion_parser()
    calls = {}
    completions = [
        parser.parse(line, calls, "flow_next")
        for line in _TRANSCRIPT.read_text().splitlines()
    ]
    completion = next(
        item for item in completions if item is not None and item.call.call_id == "next"
    )
    assert completion.call.arguments_for(
        "flow_next", JavaScriptArgumentsParser().parse
    ) == {"run_id": "isolated-run", "outputs": {}}
    assert "Flow complete." in completion.result_text
    assert (
        not CodexTranscriptReaderFactory().make_failure_classifier().failed(completion)
    )
