"""Validates routing from a delegation record to the owner's child directory."""

from collections.abc import Callable
from pathlib import Path
from typing import Protocol

from harness.delegation.delegation_record import DelegationRecord

"""
solid-name: DelegationRunPathResolving
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for resolving project-local delegation owner and child directories.
"""


class DelegationRunPathResolving(Protocol):
    def owner(self, root: Path, record: DelegationRecord, project: Path) -> Path: ...

    def child(self, root: Path, record: DelegationRecord, project: Path) -> Path: ...


"""
solid-name: DelegationRunPaths
solid-category: service
solid-spec: [SPEC-080]
solid-description: Verifies project-local ownership and derives durable storage for one delegation attempt.
"""


class DelegationRunPaths(DelegationRunPathResolving):
    def __init__(self, valid_identifier: Callable[[str], bool]) -> None:
        self._valid_identifier = valid_identifier

    def owner(self, root: Path, record: DelegationRecord, project: Path) -> Path:
        root = root.resolve()
        owner = root / record.owner_path
        if (
            record.assignment.project_identity != str(project.resolve())
            or owner == root
            or not owner.is_relative_to(root)
            or owner.resolve() != owner
        ):
            raise ValueError(
                "Delegation owner is outside the current project's run storage"
            )
        return owner

    def child(self, root: Path, record: DelegationRecord, project: Path) -> Path:
        owner = self.owner(root, record, project)
        assignment = record.assignment
        attempt = record.attempt
        if not all(
            self._valid_identifier(identifier)
            for identifier in (
                assignment.assignment_id,
                attempt.delegation_id,
                attempt.child_run_id,
            )
        ):
            raise ValueError("Invalid delegation run identifier")
        child = owner / "logs" / "delegate" / assignment.assignment_id
        if attempt.generation > 1:
            child = child / "attempts" / attempt.delegation_id
        if child.resolve() != child:
            raise ValueError("Delegation directory must stay within its owner")
        return child
