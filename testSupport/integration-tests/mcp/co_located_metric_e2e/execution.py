"""Runs metric scenarios through the shared workflow executor."""

import shutil
from collections.abc import Callable
from pathlib import Path

from testSupport.harness.session.live_session_artifact_scope import (
    LiveSessionArtifactScope,
)
from testSupport.harness.workflow.live_workflow_scenario import LiveWorkflowScenario
from testSupport.harness.workflow.parameters.empty_workflow_parameters import (
    EmptyWorkflowParameters,
)
from testSupport.harness.workflow.preserved_live_workflow_run import (
    PreservedLiveWorkflowRun,
)

"""
solid-name: CoLocatedMetricExecution
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Executes metric scenarios and preserves their source and event evidence.
"""


class CoLocatedMetricExecution:
    def __init__(
        self,
        execute: Callable[[LiveWorkflowScenario], PreservedLiveWorkflowRun],
        read: Callable[[Path], list[dict]],
        clean: Callable[[], None],
    ) -> None:
        self._execute = execute
        self._read = read
        self._clean = clean

    def run(self, workflow_path: Path) -> list[dict]:
        self._clean()
        run = self._execute(
            LiveWorkflowScenario(
                str(workflow_path),
                EmptyWorkflowParameters(),
                LiveSessionArtifactScope(
                    domain="flow-engine", scenario="co-located-metric"
                ),
            )
        )
        artifact_directory = run.session.artifact_directory
        shutil.copy2(workflow_path, artifact_directory / "workflow.yaml")
        preserved_events = artifact_directory / "flow-events.jsonl"
        shutil.copy2(run.run_directory / "events.jsonl", preserved_events)
        print(f"\nCo-located metric live artifacts: {artifact_directory}\n", flush=True)
        return self._read(preserved_events)
