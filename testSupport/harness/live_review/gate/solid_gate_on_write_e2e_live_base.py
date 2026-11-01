"""Delegates the shared live review test lifecycle."""

from pathlib import Path

from testSupport.harness.live_review.gate.live_gate_lifecycle import LiveGateLifecycle
from testSupport.harness.workflow.live_workflow_e2e_live_base import (
    LiveWorkflowE2ELiveBase,
)
from testSupport.harness.workflow.live_workflow_scenario import LiveWorkflowScenario

"""
solid-name: SolidGateOnWriteE2ELiveBase
solid-category: unit-test
solid-spec: [SPEC-036, SPEC-050]
solid-description: Exercises live legacy and aggregate workflow write-gate contracts and selected rule reviews using explicit model profiles, fixture expectations and preserved execution evidence.
"""


class SolidGateOnWriteE2ELiveBase(LiveWorkflowE2ELiveBase):
    _lifecycle: LiveGateLifecycle

    def __init__(self, lifecycle: LiveGateLifecycle) -> None:
        super().__init__("runTest")
        self._lifecycle = lifecycle

    def setUp(self) -> None:
        self._lifecycle.prepare()

    def runTest(self) -> None:
        self._lifecycle.run()

    @property
    def execution_project_root(self) -> Path:
        return self._lifecycle.project_root()

    @property
    def scenario(self) -> LiveWorkflowScenario:
        return self._lifecycle.scenario()

    def assert_workflow(self, run) -> None:
        self._lifecycle.verify_workflow(run)
