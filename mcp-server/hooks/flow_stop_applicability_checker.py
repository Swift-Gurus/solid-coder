"""Selects Stop requests for normal or explicitly bound runs."""

from flow_stop_applicability_checking import FlowStopApplicabilityChecking

"""
solid-name: FlowStopApplicabilityChecker
solid-category: service
solid-description: Selects applicable workflow Stop requests.
"""


class FlowStopApplicabilityChecker(FlowStopApplicabilityChecking):
    def __init__(self, run_id: str | None = None) -> None:
        self._run_id = run_id

    def applies(self, event: dict) -> bool:
        return self._run_id is not None or not event.get("stop_hook_active")
