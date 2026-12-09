"""Defines creation of the runner for a rule validation scenario."""

from typing import Protocol

from testSupport.workflows.review.validation.rule_validation_context import (
    RuleValidationContext,
)
from testSupport.workflows.review.validation.rule_workflow_completing import (
    RuleWorkflowCompleting,
)
from testSupport.workflows.review.validation.rule_workflow_running import (
    RuleWorkflowRunning,
)
from testSupport.workflows.review.validation.rule_workflow_starting import (
    RuleWorkflowStarting,
)

"""
solid-name: RuleWorkflowRunnerMaking
solid-category: abstraction
solid-spec: [SPEC-083]
solid-description: Contract for creating the workflow runner that matches how a rule scenario answers its analysis steps.
"""


class RuleWorkflowRunnerMaking(Protocol):
    def make(
        self,
        context: RuleValidationContext,
        starter: RuleWorkflowStarting,
        completion: RuleWorkflowCompleting,
    ) -> RuleWorkflowRunning: ...
