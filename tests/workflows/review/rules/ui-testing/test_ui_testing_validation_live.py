"""
solid-name: test_ui_testing_validation_live
solid-category: integration-test
solid-spec: [SPEC-039, SPEC-055]
solid-description: Applies the locked UI Testing workflow contract to Codex and Claude model profiles.
"""

from __future__ import annotations

import sys
from pathlib import Path

_HARNESS_DIR = Path(__file__).resolve().parents[5] / "tests/harness"
if str(_HARNESS_DIR) not in sys.path:
    sys.path.insert(0, str(_HARNESS_DIR))

from claude_test_base import ClaudeTestBase
from codex_test_base import CodexTestBase
from workflows.support.ui_testing_validation_e2e_live_base import (
    UITestingValidationE2ELiveBase,
)


class TestCodexUITestingValidationLive(
    CodexTestBase,
    UITestingValidationE2ELiveBase,
):
    __test__ = True


class TestClaudeUITestingValidationLive(
    ClaudeTestBase,
    UITestingValidationE2ELiveBase,
):
    __test__ = True
