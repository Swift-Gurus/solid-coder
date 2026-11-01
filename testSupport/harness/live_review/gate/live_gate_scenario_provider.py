from pathlib import Path

import yaml
from review.prepare_review_input import PrepareReviewInput
from source.file_analysis_source import FileAnalysisSource

from testSupport.harness.session.live_session_artifact_scope import (
    LiveSessionArtifactScope,
)
from testSupport.harness.workflow.live_workflow_scenario import LiveWorkflowScenario

"""
solid-name: LiveGateScenarioProvider
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Provides prepared live workflow execution contexts.
"""


class LiveGateScenarioProvider:
    def __init__(self, case) -> None:
        self._case = case

    def project_root(self) -> Path:
        return self._case.project.root

    def scenario(self) -> LiveWorkflowScenario:
        case = self._case
        rule = None
        if not case._packaged_rules:
            owners = {workflow.split("-test-", 1)[0] for workflow in case.WORKFLOWS}
            if len(owners) != 1:
                raise ValueError("Direct child workflows must share one scoring rule")
            owner = next(iter(owners))
            rule = yaml.safe_load(
                (
                    case.PROJECT_ROOT
                    / "workflows/review/rules"
                    / owner
                    / "workflow.yaml"
                ).read_text()
            )["rule"]
        return LiveWorkflowScenario(
            workflow_id="solid-file-review"
            if case._packaged_rules
            else case.WORKFLOWS[0],
            included_workflows=() if case._packaged_rules else case.WORKFLOWS,
            parameters=PrepareReviewInput(
                target=FileAnalysisSource(path=case.project.review_target),
                context_sources=case._context_sources,
            ),
            artifact_scope=LiveSessionArtifactScope(
                domain="review",
                scenario="-".join(case.WORKFLOWS) + "-" + case.FIXTURE.stem,
            ),
            model_context=case._model_context,
            execution_mode="aggregate",
            presentation_mode="combined",
            rule=rule,
        )
