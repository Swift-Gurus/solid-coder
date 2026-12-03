"""Adapts an injected session runner to linked transport evidence."""

from pathlib import Path

from harness.delegation.delegation_record import DelegationRecord
from harness.delegation.session.linked_session_running import LinkedSessionRunning
from harness.session.session_delegate_running import SessionDelegateRunning

"""
solid-name: InjectedLinkedSessionRunner
solid-category: adapter
solid-spec: [SPEC-080]
solid-description: Reuses an injected session transport while interpreting its outcome only as a delivery receipt.
"""


class InjectedLinkedSessionRunner(LinkedSessionRunning):
    def __init__(self, runner: SessionDelegateRunning) -> None:
        self._runner = runner

    def run(self, project: Path, record: DelegationRecord, prompt: str) -> str | None:
        return self._runner.run(prompt).rejection_reason
