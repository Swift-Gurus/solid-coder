"""Constructs protocol capture through the shared workflow run capturer."""

import unittest
from collections.abc import Callable
from functools import partial
from pathlib import Path

from testSupport.harness.session.live_session_result import LiveSessionResult
from testSupport.harness.workflow.run_capture import LiveWorkflowRunCapture

"""
solid-name: FlowContractCaptureFactory
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Creates workflow protocol artifact capture and ownership verification.
"""


class FlowContractCaptureFactory:
    def __init__(
        self,
        runs_directory: Path,
        assertions: unittest.TestCase,
        preserve: Callable[[Path, Path, LiveSessionResult], list[dict]],
        ownership: Callable[[LiveSessionResult, list[dict]], None],
    ) -> None:
        self._runs_directory = runs_directory
        self._assertions = assertions
        self._preserve = preserve
        self._ownership = ownership

    def make(
        self, workflow_path: Path
    ) -> Callable[[LiveSessionResult, set[Path]], list[dict]]:
        return LiveWorkflowRunCapture(
            self._runs_directory,
            self._assertions,
            partial(self._preserve, workflow_path),
            self._ownership,
        ).capture
