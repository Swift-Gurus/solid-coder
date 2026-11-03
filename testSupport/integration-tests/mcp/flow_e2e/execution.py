"""Executes one flow protocol scenario through the shared session capability."""

import unittest
from collections.abc import Callable
from pathlib import Path

from testSupport.harness.session.live_session_artifact_scope import (
    LiveSessionArtifactScope,
)
from testSupport.harness.session.live_session_result import LiveSessionResult

"""
solid-name: FlowContractExecution
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Executes flow protocol scenarios through the selected live backend and preserves their results.
"""


class FlowContractExecution:
    def __init__(
        self,
        assertions: unittest.TestCase,
        runs_directory: Path,
        parent_session_id: str,
        start_tool: str,
        session: Callable[[str, LiveSessionArtifactScope], LiveSessionResult],
        capture: Callable[[Path], Callable[[LiveSessionResult, set[Path]], list[dict]]],
    ) -> None:
        self._assertions = assertions
        self._runs_directory = runs_directory
        self._parent = parent_session_id
        self._start_tool = start_tool
        self._session = session
        self._capture = capture

    def run(
        self, workflow_path: Path, prohibited_prompt_fragments: list[str]
    ) -> list[dict]:
        before = (
            set(self._runs_directory.glob("*/events.jsonl"))
            if self._runs_directory.exists()
            else set()
        )
        parent_session_id = self._parent
        prompt = (
            f"# spawned-by: {parent_session_id}\n\n"
            f'Call {self._start_tool} with flow="{workflow_path}". '
            "Drive every returned step through flow_next until the flow reports done, "
            "failed, or timed out."
        )
        for fragment in prohibited_prompt_fragments:
            self._assertions.assertNotIn(fragment, prompt)
        session = self._session(
            prompt,
            LiveSessionArtifactScope(
                domain="flow-engine", scenario="workflow-contract"
            ),
        )
        return self._capture(workflow_path)(session, before)
