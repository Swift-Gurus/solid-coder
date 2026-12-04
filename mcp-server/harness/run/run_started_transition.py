"""Restores linked run identity from the authoritative start event."""

from datetime import datetime

"""
solid-name: RunStartedTransition
solid-category: service
solid-spec: [SPEC-080]
solid-description: Restores a linked run's issued delegation identity during event replay.
"""


class RunStartedTransition:
    def apply(self, state: dict, event: dict) -> None:
        state["delegation_id"] = event.get("delegation_id")
        state["run_id"] = event.get("run_id")
        timestamp = event.get("ts")
        if isinstance(timestamp, str):
            try:
                state["started_at"] = datetime.fromisoformat(timestamp).timestamp()
            except ValueError:
                state["started_at"] = None
