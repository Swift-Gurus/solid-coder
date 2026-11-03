"""Verifies legacy comparison evidence comes from its executed transcript."""

from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

_HARNESS = Path(__file__).resolve().parents[3] / "testSupport/harness"
if str(_HARNESS) not in sys.path:
    sys.path.insert(0, str(_HARNESS))

from legacy_health_comparison.prompt_fingerprint_reader_factory import (
    LegacyPromptFingerprintReaderFactory,
)

"""
solid-name: TestLegacyHealthComparisonEvidence
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Verifies the fingerprint identifies the exact executed legacy review prompt.
"""


class TestLegacyHealthComparisonEvidence(unittest.TestCase):
    def test_hashes_the_exact_executed_health_prompt(self) -> None:
        review_prompt = (
            "# spawned-by: child\n\n"
            "You are a SOLID code quality gate doing a pre-write check.\n"
            "<detection-instructions>executed</detection-instructions>"
        )
        event = {
            "timestamp": "2026-01-01T00:00:00Z",
            "type": "response_item",
            "payload": {
                "type": "message",
                "role": "user",
                "content": [{"type": "input_text", "text": review_prompt}],
            },
        }
        with tempfile.TemporaryDirectory() as directory:
            transcript = Path(directory) / "rollout.jsonl"
            transcript.write_text(json.dumps(event) + "\n", encoding="utf-8")

            _, digest = LegacyPromptFingerprintReaderFactory().make()(transcript)

        self.assertEqual(
            digest,
            hashlib.sha256(review_prompt.encode("utf-8")).hexdigest(),
        )
