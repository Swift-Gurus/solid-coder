"""Retrieves the session identity recorded in a Codex transcript."""

"""
solid-name: ConfiguredDelegationTraceMetadata
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Retrieves session identity and ownership metadata from a recorded provider transcript.
"""


class ConfiguredDelegationTraceMetadata:
    def metadata(self, trace: list[dict]) -> dict:
        return next(
            event["payload"] for event in trace if event["type"] == "session_meta"
        )
