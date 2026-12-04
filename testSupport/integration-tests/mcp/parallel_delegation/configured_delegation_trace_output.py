"""Decodes the tool result payloads captured in Codex transcripts."""

import json

"""
solid-name: ConfiguredDelegationTraceOutput
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Normalizes structured tool results captured by the configured workflow host.
"""


class ConfiguredDelegationTraceOutput:
    def decoded(self, output: object) -> dict:
        if isinstance(output, list):
            texts = [
                entry["text"] for entry in output if entry.get("type") == "input_text"
            ]
        else:
            texts = [output]
        for text in texts:
            if isinstance(text, str) and text.lstrip().startswith("{"):
                return json.loads(text)
        return {}
