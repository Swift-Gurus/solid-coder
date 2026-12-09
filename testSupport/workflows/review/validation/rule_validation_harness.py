"""Groups the collaborators one rule validation suite works with."""

from dataclasses import dataclass
from pathlib import Path

from harness.project_context import ProjectDirectory
from harness.run.flow_run_orchestrating import FlowRunOrchestrating

from testSupport.workflows.review.validation.rule_applicability_assertions import (
    RuleApplicabilityAssertions,
)
from testSupport.workflows.review.validation.rule_metric_audit_assertions import (
    RuleMetricAuditAssertions,
)
from testSupport.workflows.review.validation.rule_prompt_assertions import (
    RulePromptAssertions,
)
from testSupport.workflows.review.validation.rule_result_reading import (
    RuleResultReading,
)
from testSupport.workflows.review.validation.rule_review_unit_fixture import (
    RuleReviewUnitFixture,
)
from testSupport.workflows.review.validation.rule_scoring_assertions import (
    RuleScoringAssertions,
)
from testSupport.workflows.review.validation.rule_step_output_providing import (
    RuleStepOutputProviding,
)
from testSupport.workflows.review.validation.rule_workflow_loading import (
    RuleWorkflowLoading,
)
from testSupport.workflows.review.validation.rule_workflow_running import (
    RuleWorkflowRunning,
)
from testSupport.workflows.review.validation.rule_workflow_starting import (
    RuleWorkflowStarting,
)

"""
solid-name: RuleValidationHarness
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Provides the shared context an executable rule validation suite needs to run a scenario and assert its outcome.
"""


@dataclass(frozen=True)
class RuleValidationHarness:
    project_root: Path
    project_directory: ProjectDirectory
    orchestrator: FlowRunOrchestrating
    fixture: RuleReviewUnitFixture
    starter: RuleWorkflowStarting
    runner: RuleWorkflowRunning
    outputs: RuleStepOutputProviding
    results: RuleResultReading
    workflows: RuleWorkflowLoading
    prompts: RulePromptAssertions
    scoring: RuleScoringAssertions
    applicability: RuleApplicabilityAssertions
    audit: RuleMetricAuditAssertions
