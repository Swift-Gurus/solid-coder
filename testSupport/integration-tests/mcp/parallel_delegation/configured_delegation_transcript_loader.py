"""Loads configured host transcripts for native thread verification."""

import json
from pathlib import Path

"""
solid-name: ConfiguredDelegationTranscriptLoader
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Loads provider transcripts recorded during a configured delegation run.
"""


class ConfiguredDelegationTranscriptLoader:
    def read(self, artifacts: Path) -> list[list[dict]]:
        traces = [
            [json.loads(line) for line in path.read_text().splitlines()]
            for path in (artifacts / "codex-runtime/sessions").rglob("rollout-*.jsonl")
        ]
        assert traces, f"No Codex session traces at {artifacts}"
        return traces
