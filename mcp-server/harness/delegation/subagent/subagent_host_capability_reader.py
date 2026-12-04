"""Reads explicit native-launch information from the current workflow driver."""

from collections.abc import Mapping
from typing import Protocol

from harness.delegation.subagent.subagent_host_capability import SubagentHostCapability
from transport.call_meta_providing import CallMetaProviding

NATIVE_SUBAGENT_SLOTS_ENV = "SOLID_CODER_SUBAGENT_SLOTS"

"""
solid-name: SubagentHostCapabilityReading
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for reading host-provided native subagent availability and capacity.
"""


class SubagentHostCapabilityReading(Protocol):
    def read(self) -> SubagentHostCapability: ...


"""
solid-name: SubagentHostCapabilityReader
solid-category: adapter
solid-spec: [SPEC-080]
solid-description: Reads native-agent capability from explicit MCP metadata or a configured worker's scoped environment.
"""


class SubagentHostCapabilityReader(SubagentHostCapabilityReading):
    def __init__(
        self, metadata: CallMetaProviding, environment: Mapping[str, str]
    ) -> None:
        self._metadata = metadata
        self._environment = environment

    def read(self) -> SubagentHostCapability:
        configured = self._environment.get(NATIVE_SUBAGENT_SLOTS_ENV, "")
        metadata = self._metadata.get_current_call_meta().get("solidCoderWorkflowHost")
        host = metadata if isinstance(metadata, Mapping) else {}
        available = host.get("native_subagents")
        capacity = host.get("max_subagents")
        limit = int(configured) if configured.isdecimal() else None
        if type(capacity) is int and capacity >= 0:
            limit = capacity if limit is None else min(limit, capacity)
        return SubagentHostCapability(
            available=(
                available
                if isinstance(available, bool)
                else True
                if configured.isdecimal()
                else None
            ),
            max_subagents=limit,
        )
