"""
solid-name: test_isp_validation_live
solid-category: integration-test
solid-spec: [SPEC-039]
solid-description: Applies the exact ISP workflow contract to Codex and Claude model-profile test bases.

Run one backend explicitly:
    python3 -m pytest tests/workflows/review/rules/isp/test_isp_validation_live.py::TestCodexISPValidationLive -v -s
    python3 -m pytest tests/workflows/review/rules/isp/test_isp_validation_live.py::TestClaudeISPValidationLive -v -s
"""

from __future__ import annotations

import sys
from pathlib import Path

_HARNESS_DIR = Path(__file__).resolve().parents[5] / "tests/harness"
if str(_HARNESS_DIR) not in sys.path:
    sys.path.insert(0, str(_HARNESS_DIR))

from claude_test_base import ClaudeTestBase
from codex_test_base import CodexTestBase
from workflows.support.isp_validation_e2e_live_base import ISPValidationE2ELiveBase


class TestCodexISPValidationLive(CodexTestBase, ISPValidationE2ELiveBase):
    __test__ = True


class TestClaudeISPValidationLive(ClaudeTestBase, ISPValidationE2ELiveBase):
    __test__ = True
