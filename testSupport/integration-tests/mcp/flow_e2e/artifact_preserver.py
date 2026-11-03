"""Preserves the workflow package and protocol event evidence."""

import shutil
import unittest
from collections.abc import Callable
from pathlib import Path

from testSupport.harness.session.live_session_result import LiveSessionResult

"""
solid-name: FlowContractArtifactPreserver
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Preserves workflow packages and their exact protocol event evidence.
"""


class FlowContractArtifactPreserver:
    def __init__(
        self, assertions: unittest.TestCase, read: Callable[[Path], list[dict]]
    ) -> None:
        self._assertions = assertions
        self._read = read

    def preserve(
        self, workflow_path: Path, events_path: Path, session_result: LiveSessionResult
    ) -> list[dict]:
        preserved_workflow = session_result.artifact_directory / "workflow"
        shutil.copytree(workflow_path.parent, preserved_workflow)
        preserved_events_path = session_result.artifact_directory / "flow-events.jsonl"
        shutil.copy2(events_path, preserved_events_path)
        events = self._read(preserved_events_path)
        self._assertions.assertTrue(
            preserved_workflow.joinpath(workflow_path.name).is_file()
        )
        self._assertions.assertEqual(
            preserved_events_path.read_bytes(),
            events_path.read_bytes(),
        )
        print(
            f"\nLive flow artifacts: {session_result.artifact_directory}\n",
            flush=True,
        )
        return events
