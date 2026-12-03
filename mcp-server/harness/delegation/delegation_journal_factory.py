"""Composes the project-local delegation journal with its typed codec."""

from collections.abc import Callable
from time import time

from harness.delegation.delegation_database import DelegationDatabase
from harness.delegation.delegation_journal import DelegationJournal
from harness.delegation.delegation_record import DelegationRecord
from pydantic import TypeAdapter

"""
solid-name: DelegationJournalFactory
solid-category: factory
solid-spec: [SPEC-080]
solid-description: Provides the same delegation persistence wiring to MCP and Stop.
"""


class DelegationJournalFactory:
    def make(self, clock: Callable[[], float] = time) -> DelegationJournal:
        return DelegationJournal(
            DelegationDatabase(), TypeAdapter(DelegationRecord), clock
        )
