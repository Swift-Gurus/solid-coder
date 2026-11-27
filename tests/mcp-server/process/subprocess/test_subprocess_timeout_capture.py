"""Verifies the shared subprocess execution boundary."""

import subprocess
import unittest
from unittest.mock import Mock, patch

from process.subprocess.subprocess_adapter import SubprocessAdapter
from process.subprocess.subprocess_error import SubprocessError

"""
solid-name: TestSubprocessTimeoutCapture
solid-category: unit-test
solid-description: Verifies partial subprocess output survives timeout failure propagation.
"""


class TestSubprocessTimeoutCapture(unittest.TestCase):
    def test_timeout_captures_partial_output_before_existing_error(self):
        capture = Mock()
        adapter = SubprocessAdapter(capture=capture)
        failure = subprocess.TimeoutExpired(
            "client", 5, output="partial", stderr="failure"
        )

        with (
            patch(
                "process.subprocess.subprocess_adapter.subprocess.run",
                side_effect=failure,
            ),
            self.assertRaises(SubprocessError),
        ):
            adapter.run(["client"], timeout=5)

        capture.assert_called_once_with("partial", "failure")
