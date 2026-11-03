"""Defines the existing configurable legacy health comparison entry point."""

from __future__ import annotations

import sys
import unittest
from collections.abc import Callable
from pathlib import Path
from typing import ClassVar

_HARNESS = Path(__file__).resolve().parents[4] / "testSupport/harness"
_MCP_SERVER = _HARNESS.parents[1] / "mcp-server"
for _directory in (_HARNESS, _MCP_SERVER, _MCP_SERVER / "health"):
    if str(_directory) not in sys.path:
        sys.path.insert(0, str(_directory))
from legacy_health_comparison.contract_factory import LegacyHealthComparisonFactory
from legacy_health_comparison.settings import LegacyComparisonSettings

from testSupport.harness.session.live_test_base import LiveTestBase
from testSupport.workflows.review.expectations.live_rule_validation_expectation import (
    LiveRuleValidationExpectation,
)

_MAKE = LegacyHealthComparisonFactory().make
"""
solid-name: LegacyHealthComparisonE2ELiveBase
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Coordinates the configured legacy health comparison contract.
"""


class LegacyHealthComparisonE2ELiveBase(unittest.TestCase, LiveTestBase):
    __test__ = False

    MODEL_PROFILE: ClassVar[str] = "codex"
    ARTIFACT_SCENARIO: ClassVar[str] = "legacy-smoke"
    FIXTURE: ClassVar[Path | None] = None
    EXPECTED_RULE: ClassVar[LiveRuleValidationExpectation | None] = None
    EXPECTED_UNIT_NAME: ClassVar[str] = ""
    EXPECTED_RULE_IDS: ClassVar[list[str]] = [
        "code-smells",
        "dry",
        "frontmatter",
        "isp",
        "lsp",
        "ocp",
        "srp",
    ]
    EXPECTED_PROMPT_MARKERS: ClassVar[list[str]] = [
        "## CODE-SMELLS",
        "## DRY",
        "## FRONTMATTER",
        "## ISP",
        "## LSP",
        "## OCP",
        "## SRP",
    ]

    def __init__(
        self,
        methodName: str = "runTest",
        *,
        make: Callable[
            [unittest.TestCase], Callable[[LegacyComparisonSettings, str], None]
        ] = _MAKE,
    ) -> None:
        unittest.TestCase.__init__(self, methodName)
        self._make = make

    def test_legacy_health_satisfies_its_live_contract(self) -> None:
        settings = LegacyComparisonSettings(
            self.MODEL_PROFILE,
            self.ARTIFACT_SCENARIO,
            self.FIXTURE,
            self.EXPECTED_RULE,
            self.EXPECTED_UNIT_NAME,
            self.EXPECTED_RULE_IDS,
            self.EXPECTED_PROMPT_MARKERS,
        )
        self._make(self)(settings, self.parent_session_id)
