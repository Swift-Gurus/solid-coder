from typing import Protocol

from harness.delegation.delegation_schema_executing import DelegationSchemaExecuting

"""
solid-name: DelegationDriverSchemaPreparing
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for preparing persistent driver association storage in a delegation transaction.
"""


class DelegationDriverSchemaPreparing(Protocol):
    def prepare(self, connection: DelegationSchemaExecuting) -> None: ...


"""
solid-name: DelegationDriverSchema
solid-category: storage
solid-spec: [SPEC-080]
solid-description: Prepares project-local storage for delegation drivers and retired owners.
"""


class DelegationDriverSchema(DelegationDriverSchemaPreparing):
    def prepare(self, connection: DelegationSchemaExecuting) -> None:
        connection.execute(
            """CREATE TABLE IF NOT EXISTS delegation_drivers (
                session_id TEXT NOT NULL,
                owner_id TEXT NOT NULL,
                PRIMARY KEY (session_id, owner_id)
            )"""
        )
        connection.execute(
            "CREATE INDEX IF NOT EXISTS delegation_driver_owner ON delegation_drivers (owner_id)"
        )
        connection.execute(
            """CREATE TABLE IF NOT EXISTS delegation_retired_owners (
                owner_id TEXT PRIMARY KEY
            )"""
        )
