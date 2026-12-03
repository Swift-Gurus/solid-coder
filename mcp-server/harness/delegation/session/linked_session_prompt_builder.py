"""Builds a session's instructions from its durable issued workflow call."""

import json
from dataclasses import asdict
from typing import Protocol

from harness.delegation.delegation_start_call import DelegationStartCall
from harness.delegation.subagent.native_subagent_launch_instructions import (
    NATIVE_SUBAGENT_COMPLETION_INSTRUCTIONS,
    NATIVE_SUBAGENT_LAUNCH_INSTRUCTIONS,
)

"""
solid-name: LinkedSessionPromptBuilding
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for instructing one hosted worker to follow its assigned MCP workflow.
"""


class LinkedSessionPromptBuilding(Protocol):
    def build(self, start: DelegationStartCall) -> str: ...


"""
solid-name: LinkedSessionPromptBuilder
solid-category: service
solid-spec: [SPEC-080]
solid-description: Instructs a session to drive its issued workflow and service authorized descendant launches.
"""


class LinkedSessionPromptBuilder(LinkedSessionPromptBuilding):
    def build(self, start: DelegationStartCall) -> str:
        return (
            "Call the MCP tool with the exact arguments below. Perform the returned steps, "
            "submitting their outputs through flow_next with the returned child run_id on every call. "
            "If a response issues delegations, launch one native subagent for each issued start call. "
            f"{NATIVE_SUBAGENT_LAUNCH_INSTRUCTIONS} "
            f"{NATIVE_SUBAGENT_COMPLETION_INSTRUCTIONS} "
            "Launch available workers concurrently. For an automatic session group, follow the join "
            "instruction once and let flow_next remain pending. Continue until the current "
            "workflow reaches a terminal status. Its outputs are recorded by the engine.\n\n"
            f"{json.dumps(asdict(start))}"
        )
