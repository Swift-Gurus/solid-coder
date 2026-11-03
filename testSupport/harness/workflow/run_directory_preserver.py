"""Preserves the canonical workflow run directory."""

import shutil
from collections.abc import Callable
from pathlib import Path

from testSupport.harness.session.live_session_result import LiveSessionResult
from testSupport.harness.workflow.preserved_live_workflow_run import (
    PreservedLiveWorkflowRun,
)

"""
solid-name: WorkflowRunDirectoryPreserver
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Preserves and verifies the complete canonical workflow run directory.
"""


class WorkflowRunDirectoryPreserver:
    def __init__(self, verify_tree: Callable[[Path, Path], None]) -> None:
        self._verify_tree = verify_tree

    def preserve(
        self, events_path: Path, session: LiveSessionResult
    ) -> PreservedLiveWorkflowRun:
        preserved = session.artifact_directory / "flow-run"
        shutil.copytree(events_path.parent, preserved)
        self._verify_tree(events_path.parent, preserved)
        return PreservedLiveWorkflowRun(session=session, run_directory=preserved)
