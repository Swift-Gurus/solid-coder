"""Checks subprocess boundaries without a preloaded compatibility module."""

import subprocess
import sys
from pathlib import Path
from unittest import TestCase

"""
solid-name: TestSubprocessImports
solid-category: unit-test
solid-spec: [SPEC-075]
solid-description: Verifies subprocess modules can load independently in a fresh interpreter.
"""


class TestSubprocessImports(TestCase):
    def test_boundary_modules_load_before_the_compatibility_module(self):
        source_root = Path(__file__).resolve().parents[4] / "mcp-server"
        for module in (
            "process.subprocess.subprocess_adapter",
            "process.subprocess.subprocess_json_runner",
        ):
            with self.subTest(module=module):
                result = subprocess.run(
                    [
                        sys.executable,
                        "-I",
                        "-c",
                        "import importlib, sys; sys.path.insert(0, sys.argv[1]); importlib.import_module(sys.argv[2])",
                        str(source_root),
                        module,
                    ],
                    capture_output=True,
                    text=True,
                    timeout=10,
                    check=False,
                )
                self.assertEqual(result.returncode, 0, result.stderr)
