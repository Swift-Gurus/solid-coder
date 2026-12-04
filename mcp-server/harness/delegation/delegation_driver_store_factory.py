from harness.delegation.delegation_database import DelegationDatabase
from harness.delegation.delegation_driver_schema import DelegationDriverSchema
from harness.delegation.delegation_driver_store import DelegationDriverStore
from harness.run.runs_base_dir_resolving import RunsBaseDirResolving
from harness.session.session_id_reading import SessionIdReading

"""
solid-name: DelegationDriverStoreFactory
solid-category: factory
solid-spec: [SPEC-080]
solid-description: Provides project-local storage for workflow driver associations and retirement.
"""


class DelegationDriverStoreFactory:
    def make(
        self, root: RunsBaseDirResolving, session: SessionIdReading
    ) -> DelegationDriverStore:
        return DelegationDriverStore(
            root, DelegationDatabase(), session, DelegationDriverSchema()
        )
