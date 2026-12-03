"""Groups the isolated state for a configured delegation run."""

from dataclasses import dataclass
from pathlib import Path

from parallel_delegation.linked_flow_process import LinkedFlowProcess

"""
solid-name: ConfiguredDelegationProject
solid-category: model
solid-spec: [SPEC-080]
solid-description: Groups the isolated project, event storage, and preparation endpoint for configured delegation verification.
"""


@dataclass(frozen=True)
class ConfiguredDelegationProject:
    project: Path
    runs: Path
    environment: dict[str, str]
    preparation: LinkedFlowProcess
