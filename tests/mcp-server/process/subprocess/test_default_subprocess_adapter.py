"""Verifies the shared subprocess execution boundary."""

import subprocess
import unittest
from unittest.mock import patch

from process.subprocess.subprocess_adapter import SubprocessAdapter

"""
solid-name: TestDefaultSubprocessAdapter
solid-category: unit-test
solid-description: Verifies default subprocess execution compatibility.
"""


class TestDefaultSubprocessAdapter(unittest.TestCase):
    def test_default_invocation_retains_its_existing_contract(self):
        result = subprocess.CompletedProcess(["client"], 0, "result", "")
        with patch(
            "process.subprocess.subprocess_adapter.subprocess.run", return_value=result
        ) as invoke:
            observed = SubprocessAdapter().run(["client"])

        invoke.assert_called_once_with(
            ["client"], capture_output=True, text=True, check=False
        )
        self.assertEqual(observed, (True, "result", ""))
