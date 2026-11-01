"""Defines live review execution-context access."""

from pathlib import Path
from typing import Protocol

from testSupport.harness.workflow.live_workflow_scenario import LiveWorkflowScenario

"""
solid-name: LiveGateContextReading
solid-category: abstraction
solid-spec: [SPEC-039]
solid-description: Contract for accessing a live review execution context.
"""


class LiveGateContextReading(Protocol):
    def project_root(self) -> Path: ...

    def scenario(self) -> LiveWorkflowScenario: ...
