"""Persists project-local owner cancellation."""

from pathlib import Path

from harness.delegation.delegation_database import DelegationDatabaseOpening
from harness.delegation.delegation_owner_closing import DelegationOwnerClosing
from harness.delegation.delegation_owner_closure import DelegationOwnerClosure
from harness.delegation.persistence.delegation_tree_writer import DelegationTreeClosing

"""
solid-name: DelegationOwnerWriter
solid-category: storage
solid-spec: [SPEC-080]
solid-description: Persists closure for an owning workflow and its unsettled descendants.
"""


class DelegationOwnerWriter(DelegationOwnerClosing):
    def __init__(
        self, database: DelegationDatabaseOpening, tree: DelegationTreeClosing
    ) -> None:
        self._database = database
        self._tree = tree

    def close_owner(
        self, root: Path, run_id: str, outcome: DelegationOwnerClosure
    ) -> None:
        with self._database.open(root, write=True) as connection:
            self._tree.close_in(connection, run_id, outcome)
