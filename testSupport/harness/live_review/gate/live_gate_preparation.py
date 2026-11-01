import os
import shutil

from hooks.support.hook_utils import solid_coder_project_dir
from llm_config import LlmConfig

from testSupport.harness.live_review.assertions.expectation_loader import (
    LiveReviewExpectationLoader,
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
solid-name: LiveGatePreparation
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Prepares isolated live pre-write gate cases.
"""


class LiveGatePreparation:
    def __init__(self, case) -> None:
        self._case = case

    def prepare(self) -> None:
        case = self._case
        case.project = ReviewComparisonSourceProject.create(case.FIXTURE)
        case.assertions.addCleanup(case.project.cleanup)
        if case.FIXTURE is not None and case.FIXTURE.parent.name == case.FIXTURE.stem:
            sources = case.project.root / "Sources"
            shutil.rmtree(sources / "Candidates")
            for name, support in (
                ("shared", case.FIXTURE.parent.parent / "support"),
                ("fixture", case.FIXTURE.parent / "support"),
            ):
                if support.is_dir():
                    shutil.copytree(support, sources / "Support" / name)
        if case.EXPECTATION_PATHS:
            expected = LiveReviewExpectationLoader().load(case.EXPECTATION_PATHS[0])
            case._expectations = [expected]
            case.EXPECTED_DECISION = expected.decision
            case.EXPECTED_UNIT_NAMES = expected.unit_names
        case.content = case.project.review_target.read_text(encoding="utf-8")
        case.project.review_target.unlink()
        configuration = case.project.root / ".solid-coder" / "config.toml"
        configuration.parent.mkdir()
        configuration.write_text(
            "code_review_on_write_enabled = true\n"
            f'[feature_flags]\nhealth_check_mode = "{case.HEALTH_CHECK_MODE}"\n'
            f'flow_submission_format = "{case.SUBMISSION_FORMAT}"\n',
            encoding="utf-8",
        )
        case.profile = ModelProfileLoader(
            project_root=case.PROJECT_ROOT,
            toml_loader=HookUtilsTomlLoader(),
        ).load(case.MODEL_PROFILE)
        case.llm = LlmConfig.model_validate(case.profile.llm)
        if case.llm.backend == "claude":
            case.assertions.assertTrue(
                os.environ.get("ANTHROPIC_API_KEY"),
                "The real Claude write gate requires ANTHROPIC_API_KEY; "
                "otherwise its availability guard bypasses review.",
            )
        case.audit = solid_coder_project_dir(case.project.root)
        case.artifacts = LiveSessionArtifactDirectoryCreator().create(
            case.PROJECT_ROOT,
            case.llm.backend,
            LiveSessionArtifactScope(
                domain="gate",
                scenario=f"{case.HEALTH_CHECK_MODE}-{case.EXPECTED_DECISION}-{case.SUBMISSION_FORMAT}",
            ),
        )
        shutil.copytree(case.project.root, case.artifacts / "input-project")
        (case.artifacts / "prospective-source.swift").write_text(
            case.content,
            encoding="utf-8",
        )
        shutil.copy2(case.profile.profile_path, case.artifacts / "model-profile.toml")
        (case.artifacts / "canonical-audit-path.txt").write_text(
            str(case.audit),
            encoding="utf-8",
        )
        print(f"\nGate artifacts: {case.artifacts}\nCanonical audit: {case.audit}")
