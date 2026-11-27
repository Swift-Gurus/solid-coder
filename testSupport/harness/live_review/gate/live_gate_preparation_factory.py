from testSupport.harness.live_review.assertions.expectation_loader import (
    LiveReviewExpectationLoader,
)
from testSupport.harness.live_review.gate.live_gate_artifact_preparation import (
    LiveGateArtifactPreparation,
)
from testSupport.harness.live_review.gate.live_gate_preparation import (
    LiveGatePreparation,
)
from testSupport.harness.live_review.gate.live_gate_preparing import (
    LiveGatePreparing,
)
from testSupport.harness.live_review.gate.live_gate_profile_preparation import (
    LiveGateProfilePreparation,
)
from testSupport.harness.live_review.gate.live_gate_project_preparation import (
    LiveGateProjectPreparation,
)
from testSupport.harness.principle.harness_factory import HookUtilsTomlLoader
from testSupport.harness.profiles.model_profile_loader import ModelProfileLoader
from testSupport.harness.review_comparison.review_comparison_source_project import (
    ReviewComparisonSourceProject,
)
from testSupport.harness.session.live_session_artifact_directory_creator import (
    LiveSessionArtifactDirectoryCreator,
)
from testSupport.harness.session.live_session_artifact_scope import (
    LiveSessionArtifactScope,
)

"""
solid-name: LiveGatePreparationFactory
solid-category: unit-test
solid-description: Constructs reusable project, profile and artifact preparation capabilities.
"""


class LiveGatePreparationFactory:
    def make(self, case) -> LiveGatePreparing:
        project = LiveGateProjectPreparation(
            case, ReviewComparisonSourceProject, LiveReviewExpectationLoader()
        )
        profile = LiveGateProfilePreparation(
            case,
            ModelProfileLoader(
                project_root=case.PROJECT_ROOT, toml_loader=HookUtilsTomlLoader()
            ),
        )
        artifacts = LiveGateArtifactPreparation(
            case, LiveSessionArtifactDirectoryCreator(), LiveSessionArtifactScope
        )
        return LiveGatePreparation(project, profile, artifacts)
