import shutil

from hooks.support.hook_utils import solid_coder_project_dir

from testSupport.harness.live_review.gate.live_gate_fixture_contracts import (
    LiveGateArtifactDirectoryCreating,
    LiveGateArtifactScopeCreating,
)
from testSupport.harness.live_review.gate.live_gate_preparing import LiveGatePreparing

"""
solid-name: LiveGateArtifactPreparation
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Preserves request inputs and allocates registered artifact storage for an isolated review.
"""


class LiveGateArtifactPreparation(LiveGatePreparing):
    def __init__(
        self,
        case,
        directories: LiveGateArtifactDirectoryCreating,
        scopes: LiveGateArtifactScopeCreating,
    ) -> None:
        self._case = case
        self._directories = directories
        self._scopes = scopes

    def prepare(self) -> None:
        case = self._case
        case.audit = solid_coder_project_dir(case.project.root)
        scenario = (
            f"parallel-{case.PARALLEL_DELEGATE}-{case.FIXTURE.stem}"
            if case.PARALLEL_DELEGATE
            else f"{case.HEALTH_CHECK_MODE}-{case.EXPECTED_DECISION}-{case.SUBMISSION_FORMAT}"
        )
        case.artifacts = self._directories.create(
            case.PROJECT_ROOT,
            case.llm.backend,
            self._scopes(
                domain="gate",
                scenario=scenario,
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
