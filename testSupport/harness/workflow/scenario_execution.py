"""Coordinates scenario preparation, session execution and run capture."""

from collections.abc import Callable
from pathlib import Path

from testSupport.harness.session.live_session_artifact_scope import (
    LiveSessionArtifactScope,
)
from testSupport.harness.session.live_session_result import LiveSessionResult
from testSupport.harness.workflow.live_workflow_scenario import LiveWorkflowScenario
from testSupport.harness.workflow.preserved_live_workflow_run import (
    PreservedLiveWorkflowRun,
)

"""
solid-name: LiveWorkflowScenarioExecution
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Coordinates scenario preparation, live execution and canonical run preservation.
"""


class LiveWorkflowScenarioExecution:
    def __init__(
        self,
        runs_directory: Path,
        wrap: Callable[[LiveWorkflowScenario], LiveWorkflowScenario],
        prompt: Callable[[LiveWorkflowScenario], str],
        session: Callable[[str, LiveSessionArtifactScope], LiveSessionResult],
        capture: Callable[[LiveSessionResult, set[Path]], PreservedLiveWorkflowRun],
    ) -> None:
        self._runs_directory = runs_directory
        self._wrap = wrap
        self._prompt = prompt
        self._session = session
        self._capture = capture

    def run(self, scenario: LiveWorkflowScenario) -> PreservedLiveWorkflowRun:
        scenario = self._wrap(scenario)
        before = (
            set(self._runs_directory.glob("*/events.jsonl"))
            if self._runs_directory.exists()
            else set()
        )
        session = self._session(self._prompt(scenario), scenario.artifact_scope)
        return self._capture(session, before)
