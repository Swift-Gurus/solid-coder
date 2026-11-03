"""Selects persisted events for one flow step."""

"""
solid-name: FlowStepEventSelector
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Selects persisted flow events by step identity and event kind.
"""


class FlowStepEventSelector:
    def select(
        self,
        events: list[dict],
        event_type: str,
        step_id: str,
    ) -> list[dict]:
        return [
            event
            for event in events
            if event.get("event") == event_type and event.get("step_id") == step_id
        ]
