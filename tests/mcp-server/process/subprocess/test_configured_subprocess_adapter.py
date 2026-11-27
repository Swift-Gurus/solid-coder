"""Verifies the shared subprocess execution boundary."""

import subprocess
import unittest
from unittest.mock import Mock, patch

from process.subprocess.subprocess_adapter import SubprocessAdapter

"""
solid-name: TestConfiguredSubprocessAdapter
solid-category: unit-test
solid-description: Verifies configured subprocess contexts and complete output capture.
"""


class TestConfiguredSubprocessAdapter(unittest.TestCase):
    def test_context_arguments_and_raw_capture_are_forwarded(self):
        capture = Mock()
        result = subprocess.CompletedProcess(["client"], 0, " result \n", " detail \n")
        environment = {"CHILD_ONLY": "configured"}
        adapter = SubprocessAdapter(
            environment=environment, arguments=("tail",), capture=capture
        )

        with patch(
            "process.subprocess.subprocess_adapter.subprocess.run", return_value=result
        ) as invoke:
            observed = adapter.run(["client"], timeout=5, cwd="/project")

        invoke.assert_called_once_with(
            ["client", "tail"],
            capture_output=True,
            text=True,
            check=False,
            timeout=5,
            cwd="/project",
            env=environment,
        )
        capture.assert_called_once_with(" result \n", " detail \n")
        self.assertEqual(observed, (True, "result", "detail"))
