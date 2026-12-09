"""Groups the project facts available while composing a rule validation harness."""

from dataclasses import dataclass
from pathlib import Path

from harness.project_context import ProjectDirectory
from harness.run.flow_run_orchestrating import FlowRunOrchestrating

from testSupport.workflows.review.validation.rule_validation_scenario import (
    RuleValidationScenario,
)

"""
solid-name: RuleValidationContext
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Carries the temporary project, orchestrator, and scenario available when composing the helpers of one rule validation.
"""


@dataclass(frozen=True)
class RuleValidationContext:
    project_root: Path
    project_directory: ProjectDirectory
    orchestrator: FlowRunOrchestrating
    scenario: RuleValidationScenario
