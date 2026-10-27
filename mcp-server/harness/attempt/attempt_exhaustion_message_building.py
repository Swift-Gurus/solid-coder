"""Defines construction of exhausted-attempt diagnostics."""

from __future__ import annotations

from typing import Protocol

from harness.attempt.exhausted_attempt import ExhaustedAttempt
from harness.models import RunState

"""
solid-name: AttemptExhaustionMessageBuilding
solid-category: abstraction
solid-spec: [SPEC-010, SPEC-031]
solid-description: Contract for creating diagnostics for exhausted workflow attempts.
"""


class AttemptExhaustionMessageBuilding(Protocol):
    def build(
        self,
        exhausted: ExhaustedAttempt,
        run_state: RunState,
        events_path: str,
    ) -> str: ...
