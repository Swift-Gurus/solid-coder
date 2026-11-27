from __future__ import annotations

from dataclasses import dataclass

from harness.flow.flow_next_result import FlowNextResult
from harness.models import RunState

"""
solid-name: SubmissionOutcome
solid-category: model
solid-description: Represents submitted workflow outcomes and eligible flat addresses.
"""


@dataclass(frozen=True)
class SubmissionOutcome:
    run_state: RunState | None = None
    terminal: FlowNextResult | None = None
    previous_submission_ids: tuple[str, ...] | None = None
