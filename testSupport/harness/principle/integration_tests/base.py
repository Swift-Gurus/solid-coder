"""
solid-name: IntegrationTestBase
solid-category: utility
solid-description: Base class for principle review integration tests. Discovers all
principles with fixture tests, validates their expectations before model execution,
and fails when apply or health results do not match the declared expectations.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path
from typing import ClassVar

_INTEGRATION_DIR = Path(__file__).resolve().parent
_HARNESS_DIR = Path(__file__).resolve().parents[4] / "testSupport/harness"
_PROJECT_ROOT = _HARNESS_DIR.parents[1]

for _d in (
    str(_HARNESS_DIR),
    str(Path(__file__).resolve().parents[4] / "tests/harness"),
):
    if _d not in sys.path:
        sys.path.insert(0, _d)

from testSupport.harness.principle.expectation_loader import ExpectationLoader
from testSupport.harness.principle.fixture_discovery import FixtureDiscovery
from testSupport.harness.principle.harness_factory import HarnessFactory
from testSupport.harness.principle.path_resolver import PathResolver


class IntegrationTestBase(unittest.TestCase):
    """Base class for end-to-end principle review integration tests.

    Not collected directly by pytest — subclasses are the concrete test targets.

    Subclasses must set MODEL_PROFILE to a filename stem in models/
    (e.g. "haiku", "opus", "local"). TIMEOUT controls per-fixture seconds
    and defaults to 300 — override in subclasses that need more headroom.
    """

    __test__ = False  # prevent pytest from collecting the base class directly

    MODEL_PROFILE: ClassVar[str]
    TIMEOUT: ClassVar[int] = 300

    # ── Helpers ────────────────────────────────────────────────────────────────

    @classmethod
    def _models_dir(cls) -> Path:
        return (
            Path(__file__).resolve().parents[4]
            / "testSupport/harness/integration-tests/models"
        )

    @classmethod
    def _principles(cls) -> list[Path]:
        """Return all principle folders that have a fixtures/ subdirectory."""
        principles_root = _PROJECT_ROOT / "references" / "principles"
        if not principles_root.is_dir():
            return []
        return sorted(
            p
            for p in principles_root.iterdir()
            if p.is_dir()
            and (
                _PROJECT_ROOT
                / "testSupport/flow-engine/rules"
                / p.name.lower()
                / "fixtures"
            ).is_dir()
        )

    def _run_principle(self, principle_folder: Path, flow: str) -> None:
        """Run one principle and require its declared expectations to match."""
        print(
            f"\n  [{self.MODEL_PROFILE}] {principle_folder.name} / {flow} "
            f"(timeout={self.TIMEOUT}s) ...",
            flush=True,
        )
        factory = HarnessFactory()
        runner = factory.build(
            project_root=_PROJECT_ROOT,
            principle_folder=_PROJECT_ROOT
            / "references"
            / "principles"
            / principle_folder.name,
            profile_dir=self._models_dir(),
        )
        passed = runner.run(
            principle_path=f"references/principles/{principle_folder.name}",
            flow=flow,
            fixture_filter=None,
            model_name=self.MODEL_PROFILE,
            timeout=self.TIMEOUT,
        )
        self.assertTrue(
            passed, f"{principle_folder.name} / {flow}: expectation mismatch"
        )
        print(
            f"  [{self.MODEL_PROFILE}] {principle_folder.name} / {flow} → PASS",
            flush=True,
        )

    # ── Test methods ───────────────────────────────────────────────────────────

    def test_apply_flow(self) -> None:
        """Run apply flow for every principle with fixtures."""
        self.run_flow("apply")

    def test_health_flow(self) -> None:
        """Run health flow for every principle with fixtures."""
        self.run_flow("health")

    def run_flow(self, flow: str) -> None:
        principles = self._principles()
        if not principles:
            self.skipTest(
                "No principles with fixtures found under testSupport/flow-engine/rules/"
            )
        resolver = PathResolver(_PROJECT_ROOT)
        discovery = FixtureDiscovery()
        loader = ExpectationLoader()
        for principle in principles:
            source = resolver.resolve(f"references/principles/{principle.name}")
            pairs = discovery.discover(source)
            self.assertTrue(pairs, f"No fixtures configured for {principle.name}")
            for pair in pairs:
                loader.load(pair.expectation_path)
        for principle in principles:
            with self.subTest(principle=principle.name):
                self._run_principle(principle, flow)
