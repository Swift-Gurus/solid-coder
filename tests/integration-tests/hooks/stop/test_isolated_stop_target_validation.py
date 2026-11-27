"""Checks isolated workflow stopping through the production process."""

import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(_ROOT / "testSupport/integration-tests/hooks/stop"))

from isolated_stop_fixture import create_isolated_stop_case  # noqa: F401 — registers fixture.

"""
solid-name: TestIsolatedStopTargetValidation
solid-category: unit-test
solid-description: Verifies rejection of invalid isolated workflow stop targets.
"""


class TestIsolatedStopTargetValidation:
    def test_invalid_explicit_target_blocks_without_fallback(self, isolated_stop_case):
        case = isolated_stop_case
        case.flow.flow_start(case.workflow)

        decision = case.client.stop("missing-isolated-run")

        assert decision.get("decision") == "block", decision
        assert "missing-isolated-run" in decision["reason"]
