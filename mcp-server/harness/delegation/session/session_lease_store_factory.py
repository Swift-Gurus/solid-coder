from collections.abc import Callable

from harness.delegation.delegation_database import DelegationDatabase
from harness.delegation.session.session_lease_store import SessionLeaseStore

_SESSION_REGISTRATION_SECONDS = 10


"""
solid-name: SessionLeaseStoreFactory
solid-category: factory
solid-spec: [SPEC-080]
solid-description: Provides durable session lease storage for delegated workflow handoffs.
"""


class SessionLeaseStoreFactory:
    def make(self, clock: Callable[[], float]) -> SessionLeaseStore:
        return SessionLeaseStore(
            DelegationDatabase(), clock, _SESSION_REGISTRATION_SECONDS
        )
