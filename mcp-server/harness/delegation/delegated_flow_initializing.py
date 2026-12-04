"""Defines the linked counterpart of ordinary flow initialization."""

from typing import Protocol

from harness.flow.flow_init import FlowInit

"""
solid-name: DelegatedFlowInitializing
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for validating and resuming one issued linked workflow start.
"""


class DelegatedFlowInitializing(Protocol):
    def initialize(
        self,
        flow: str,
        delegation_id: str,
        isolated: bool,
        params: dict | None,
    ) -> FlowInit: ...
