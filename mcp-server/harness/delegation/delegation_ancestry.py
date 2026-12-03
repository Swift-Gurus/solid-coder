"""Shares include cycle ancestry with the canonical delegated child loader."""

from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar

from harness.delegation.workflow_delegation_target import WorkflowDelegationTarget

"""
solid-name: DelegationAncestry
solid-category: service
solid-spec: [SPEC-080]
solid-description: Scopes ancestor workflow identities to the load of an independent delegated workflow.
"""


class DelegationAncestry:
    def __init__(self) -> None:
        self._target: ContextVar[WorkflowDelegationTarget | None] = ContextVar(
            "delegation_target", default=None
        )

    def active(self) -> WorkflowDelegationTarget | None:
        return self._target.get()

    @contextmanager
    def scope(self, target: WorkflowDelegationTarget) -> Iterator[None]:
        token = self._target.set(target)
        try:
            yield
        finally:
            self._target.reset(token)
