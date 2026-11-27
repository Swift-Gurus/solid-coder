"""Dependencies for an isolated production-child Stop contract."""

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from string import Template

from harness.run.active_run_locating import ActiveRunLocating
from harness.run.flow_run_orchestrating import FlowRunOrchestrating

from testSupport.harness.session.live_session_result import LiveSessionResult
from testSupport.harness.workflow.preserved_live_workflow_run import (
    PreservedLiveWorkflowRun,
)

"""
solid-name: ProductionStopCase
solid-category: unit-test
solid-description: Describes isolated production-child stopping scenarios.
"""


@dataclass(frozen=True)
class ProductionStopCase:
    flow: FlowRunOrchestrating
    workflow: str
    instruction: Template
    locator: ActiveRunLocating
    preserve: Callable[[Path, LiveSessionResult], PreservedLiveWorkflowRun]
    assertions_for: Callable[[str], Callable[[PreservedLiveWorkflowRun], None]]
