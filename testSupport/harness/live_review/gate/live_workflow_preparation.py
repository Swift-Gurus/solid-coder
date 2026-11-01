import shutil

from llm_config import LlmConfig
from source.file_analysis_source import FileAnalysisSource

from testSupport.harness.live_review.assertions.expectation_loader import (
    LiveReviewExpectationLoader,
)
from testSupport.harness.principle.harness_factory import HookUtilsTomlLoader
from testSupport.harness.profiles.model_profile_loader import ModelProfileLoader
from testSupport.harness.review_comparison.review_comparison_source_project import (
    ReviewComparisonSourceProject,
)
from testSupport.harness.workflow.bundled_review_rule_policy_writer import (
    BundledReviewRulePolicyWriter,
)
from testSupport.harness.workflow.live_workflow_e2e_live_base import (
    LiveWorkflowE2ELiveBase,
)

"""
solid-name: LiveWorkflowPreparation
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Prepares isolated projects for selected workflow reviews.
"""


class LiveWorkflowPreparation:
    def __init__(self, case) -> None:
        self._case = case

    def prepare(self) -> None:
        case = self._case
        case.project = ReviewComparisonSourceProject.create(case.FIXTURE)
        case.assertions.addCleanup(case.project.cleanup)
        case.profile = ModelProfileLoader(
            case.PROJECT_ROOT, HookUtilsTomlLoader()
        ).load(case.MODEL_PROFILE)
        case.llm = LlmConfig.model_validate(case.profile.llm)
        case._expectations = [
            LiveReviewExpectationLoader().load(path, workflow)
            for path, workflow in zip(
                case.EXPECTATION_PATHS, case.WORKFLOWS, strict=True
            )
        ]
        for candidate in (case.project.root / "Sources/Candidates").glob("*.swift"):
            candidate.unlink()
        case._context_sources = []
        case.content = case.FIXTURE.read_text()
        case._model_context = (
            "Source under review:\n```swift\n" + case.content + "\n```"
        )
        siblings = list(case.FIXTURE.parent.glob("fixture-*.swift"))
        if len(siblings) <= 1:
            for companion in sorted(case.FIXTURE.parent.rglob("*.swift")):
                if companion == case.FIXTURE:
                    continue
                relative = companion.relative_to(case.FIXTURE.parent)
                destination = case.project.root / relative
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(companion, destination)
                case._context_sources.append(FileAnalysisSource(path=destination))
                text = companion.read_text()
                case.content += "\n" + text
                case._model_context += (
                    f"\nSupporting source: {relative}\n```swift\n{text}\n```"
                )
        packaged = {
            path.parent.name
            for path in (case.PROJECT_ROOT / "workflows/review/rules").glob(
                "*/workflow.yaml"
            )
        }
        case._packaged_rules = set(case.WORKFLOWS) <= packaged
        if case._packaged_rules:
            BundledReviewRulePolicyWriter(
                case.PROJECT_ROOT, case.project.root
            ).write_only(case.WORKFLOWS)
        LiveWorkflowE2ELiveBase.setUp(case.assertions)
