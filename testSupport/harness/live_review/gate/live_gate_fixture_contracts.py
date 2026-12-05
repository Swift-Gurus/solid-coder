from collections.abc import Hashable
from collections.abc import Set as AbstractSet
from pathlib import Path
from subprocess import CompletedProcess
from typing import Protocol

from testSupport.harness.live_review.assertions.expectation import LiveReviewExpectation
from testSupport.harness.review_comparison.review_comparison_source_project import (
    ReviewComparisonSourceProject,
)
from testSupport.harness.session.live_session_artifact_scope import (
    LiveSessionArtifactScope,
)

"""
solid-name: LiveGateProjectCreating
solid-category: abstraction
solid-description: Contract for constructing isolated review projects.
"""


class LiveGateProjectCreating(Protocol):
    def create(
        self, review_target_source: Path | None = None
    ) -> ReviewComparisonSourceProject: ...


"""
solid-name: LiveGateExpectationLoading
solid-category: abstraction
solid-description: Contract for loading gate fixture expectations.
"""


class LiveGateExpectationLoading(Protocol):
    def load(self, path: Path) -> LiveReviewExpectation: ...


"""
solid-name: LiveGateArtifactDirectoryCreating
solid-category: abstraction
solid-description: Contract for allocating registered live gate artifact directories.
"""


class LiveGateArtifactDirectoryCreating(Protocol):
    def create(
        self, project_root: Path, backend: str, scope: LiveSessionArtifactScope
    ) -> Path: ...


"""
solid-name: LiveGateArtifactScopeCreating
solid-category: abstraction
solid-description: Contract for constructing gate artifact scope values.
"""


class LiveGateArtifactScopeCreating(Protocol):
    def __call__(self, domain: str, scenario: str) -> LiveSessionArtifactScope: ...


"""
solid-name: LiveGateRuleCoverageVerifying
solid-category: abstraction
solid-description: Contract for comparing observed and required rule coverage.
"""


class LiveGateRuleCoverageVerifying(Protocol):
    def verify(
        self, observed: AbstractSet[Hashable], required: AbstractSet[Hashable]
    ) -> None: ...


"""
solid-name: LiveGateHookProcessRunning
solid-category: abstraction
solid-description: Contract for executing an isolated gate hook with its supplied process options.
"""


class LiveGateHookProcessRunning(Protocol):
    def run(self, command: list[str], **kwargs) -> CompletedProcess[str]: ...
