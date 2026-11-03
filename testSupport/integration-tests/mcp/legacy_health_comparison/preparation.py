"""Prepares isolated sources, model profile and audit scope for a comparison."""

from collections.abc import Callable
from pathlib import Path

from legacy_health_comparison.prepared_run import PreparedLegacyComparison
from legacy_health_comparison.settings import LegacyComparisonSettings

from testSupport.harness.principle.interfaces import ModelProfileLoading
from testSupport.harness.review_comparison.review_comparison_source_project import (
    ReviewComparisonSourceProject,
)
from testSupport.harness.session.live_session_artifact_scope import (
    LiveSessionArtifactScope,
)

"""
solid-name: LegacyComparisonPreparation
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Prepares isolated source and audit scopes for a configured legacy comparison.
"""


class LegacyComparisonPreparation:
    def __init__(
        self,
        plugin_root: Path,
        create_project: Callable[..., ReviewComparisonSourceProject],
        create_artifacts: Callable[[Path, str, LiveSessionArtifactScope], Path],
        profiles: ModelProfileLoading,
        health_directory: Callable[[Path], Path],
        register_cleanup: Callable[[Callable[[], None]], None],
    ) -> None:
        self._plugin_root = plugin_root
        self._create_project = create_project
        self._create_artifacts = create_artifacts
        self._profiles = profiles
        self._health_directory = health_directory
        self._register_cleanup = register_cleanup

    def prepare(self, settings: LegacyComparisonSettings) -> PreparedLegacyComparison:
        source = self._create_project(review_target_source=settings.fixture)
        self._register_cleanup(source.cleanup)
        artifacts = self._create_artifacts(
            self._plugin_root,
            "codex",
            LiveSessionArtifactScope(
                domain="comparison", scenario=settings.artifact_scenario
            ),
        )
        profile = self._profiles.load(settings.model_profile)
        health = self._health_directory(source.root)
        return PreparedLegacyComparison(
            source, artifacts, profile, health, frozenset(health.glob("health-*"))
        )
