"""Collects the collaborators used in a linked-delegation scenario."""

from dataclasses import dataclass
from pathlib import Path

from parallel_delegation.linked_child_execution import LinkedChildCompleting
from parallel_delegation.linked_flow_process import LinkedFlowProcess
from parallel_delegation.linked_parent_directories import LinkedParentLocating
from parallel_delegation.linked_parent_execution import LinkedParentProgressing
from parallel_delegation.project_fixture import DelegationProjectFixture

from testSupport.harness.workflow.event_reader import FlowRunEventReader

"""
solid-name: LinkedDelegationCase
solid-category: model
solid-spec: [SPEC-080]
solid-description: Groups the fixture's workflow processes and persisted run artifacts for linked-delegation verification.
"""


@dataclass(frozen=True)
class LinkedDelegationCase:
    project: DelegationProjectFixture
    parent: LinkedFlowProcess
    root: Path
    execution: LinkedParentProgressing
    children: LinkedChildCompleting
    locations: LinkedParentLocating
    events: FlowRunEventReader
