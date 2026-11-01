"""Tests for pre_write_gate.py — Python files go through the same health/frontmatter checks."""

import unittest
from pathlib import Path
from unittest.mock import patch

from _path_bootstrap import ensure_on_path

ensure_on_path(
    Path(__file__).resolve().parents[3] / "mcp-server" / "hooks",
    Path(__file__).resolve().parent,
)

from health_check_outcome import HealthCheckOutcome
from hooks._gate_fixtures import (
    FM,
    HC,
    PYTHON_CONTENT,
    SRP_VIOLATION_WITH_METRIC,
    VIOLATIONS,
    call_main,
    event,
)
from solid_coder_config import SolidCoderConfig
from test_utils import parse_hook_output


class TestGatePythonFileHandling(unittest.TestCase):
    def setUp(self):
        patcher = patch(
            "hc_config.SolidCoderConfigLoader.load",
            return_value=SolidCoderConfig(code_review_on_write_enabled=True),
        )
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_py_file_invokes_run_health(self):
        with (
            patch(FM, return_value=PYTHON_CONTENT),
            patch(HC, return_value=HealthCheckOutcome()) as hc,
        ):
            call_main(event("Write", "/src/Foo.py", PYTHON_CONTENT))
        hc.assert_called_once()

    def test_py_file_clean_allows(self):
        with (
            patch(FM, return_value=PYTHON_CONTENT),
            patch(HC, return_value=HealthCheckOutcome()),
        ):
            code, out = call_main(event("Write", "/src/Foo.py", PYTHON_CONTENT))
        self.assertEqual(code, 0)
        self.assertEqual(out, "")

    def test_py_file_violation_denies(self):
        with (
            patch(FM, return_value=PYTHON_CONTENT),
            patch(HC, return_value=HealthCheckOutcome(violations=VIOLATIONS)),
        ):
            _code, out = call_main(event("Write", "/src/Foo.py", PYTHON_CONTENT))
        h = parse_hook_output(out)
        self.assertEqual(h["permissionDecision"], "deny")
        self.assertIn("SRP", h["permissionDecisionReason"])

    def test_py_violation_with_metric_id_denies_with_issue_in_reason(self):
        with (
            patch(FM, return_value=PYTHON_CONTENT),
            patch(
                HC,
                return_value=HealthCheckOutcome(violations=SRP_VIOLATION_WITH_METRIC),
            ),
        ):
            _code, out = call_main(event("Write", "/src/Foo.py", PYTHON_CONTENT))
        h = parse_hook_output(out)
        self.assertEqual(h["permissionDecision"], "deny")
        self.assertIn("SRP", h["permissionDecisionReason"])
        self.assertIn("Multiple responsibilities", h["permissionDecisionReason"])


if __name__ == "__main__":
    unittest.main()
