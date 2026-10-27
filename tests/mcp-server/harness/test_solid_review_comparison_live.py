"""Runs the locked composite review smoke scenario through Codex Terra."""

import sys
from pathlib import Path

_HARNESS = Path(__file__).resolve().parents[3] / "tests/harness"
if str(_HARNESS) not in sys.path:
    sys.path.insert(0, str(_HARNESS))

from codex_test_base import CodexTestBase
from workflows.support.solid_review_comparison_e2e_live_base import (
    SolidReviewComparisonE2ELiveBase,
)

"""
solid-name: TestCodexSolidReviewComparisonLive
solid-category: integration-test
solid-spec: [SPEC-036, SPEC-041]
solid-description: Proves the composite workflow-review comparison path completes under the pinned Codex Terra profile before repeated measurement.
"""


class TestCodexSolidReviewComparisonLive(
    CodexTestBase,
    SolidReviewComparisonE2ELiveBase,
):
    __test__ = True
