"""Checks gate protocol isolation using local transcript records."""

import importlib.util
import tempfile
import unittest
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[4]
SPEC = importlib.util.spec_from_file_location(
    "gate_transcript_support",
    ROOT / "testSupport/harness/live-selection/fixture-1/module-4.py",
)
SUPPORT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(SUPPORT)
gate_with_transcript = SUPPORT.gate_with_transcript
completion = SUPPORT.completion


@pytest.mark.parametrize(
    "mode,tool",
    [
        ("legacy", "flow_start"),
        ("legacy", "flow_next"),
        ("workflow", "submit_batch_findings"),
    ],
)
def test_foreign_protocol_is_rejected(tmp_path, mode, tool):
    case = gate_with_transcript(tmp_path, mode, [completion(tool, "{}")])
    with pytest.raises(AssertionError):
        case.verify()


@pytest.mark.parametrize(
    "mode,tool,text",
    [
        ("legacy", "submit_batch_findings", "{}"),
        ("workflow", "flow_next", "Flow complete."),
    ],
)
def test_expected_terminal_protocol_is_accepted(tmp_path, mode, tool, text):
    case = gate_with_transcript(tmp_path, mode, [completion(tool, text)])
    case.verify()


def test_tool_after_workflow_completion_is_rejected(tmp_path):
    case = gate_with_transcript(
        tmp_path,
        "workflow",
        [
            completion("flow_next", "Flow complete."),
            completion("search_codebase", "{}"),
        ],
    )
    with pytest.raises(AssertionError, match="after review completion"):
        case.verify()


def test_missing_completion_is_rejected(tmp_path):
    case = gate_with_transcript(tmp_path, "workflow", [completion("flow_start", "{}")])
    with pytest.raises(AssertionError, match="never completed"):
        case.verify()


"""
solid-name: TestLegacyFixGuidance
solid-category: unit-test
solid-description: Verifies required legacy fix guidance remains allowed after findings submission.
"""


class TestLegacyFixGuidance(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

    def test_legacy_findings_allow_required_fix_guidance_and_submission(self):
        case = gate_with_transcript(
            self.root,
            "legacy",
            [
                completion(
                    "submit_batch_findings", '{"violations": [{"rule_id": "SRP-1"}]}'
                ),
                completion(
                    "load_fix_for_violation",
                    '{"guidance": "Separate responsibilities."}',
                ),
                completion(
                    "submit_fix", '{"complete": true, "violations_with_fixes": []}'
                ),
            ],
        )
        case.verify()

    def test_legacy_findings_do_not_allow_unrelated_followup_tools(self):
        case = gate_with_transcript(
            self.root,
            "legacy",
            [
                completion("submit_batch_findings", '{"violations": []}'),
                completion("search_codebase", "{}"),
            ],
        )
        with self.assertRaisesRegex(AssertionError, "after review completion"):
            case.verify()
