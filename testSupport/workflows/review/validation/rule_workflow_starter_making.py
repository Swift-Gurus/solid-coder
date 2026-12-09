"""Defines creation of the starter for a rule validation scenario."""

from typing import Protocol

from testSupport.workflows.review.validation.rule_validation_context import (
    RuleValidationContext,
)
from testSupport.workflows.review.validation.rule_workflow_starting import (
    RuleWorkflowStarting,
)

"""
solid-name: RuleWorkflowStarterMaking
solid-category: abstraction
solid-spec: [SPEC-083]
solid-description: Contract for creating the workflow starter that matches how a rule scenario supplies its review unit.
"""


class RuleWorkflowStarterMaking(Protocol):
    def make(self, context: RuleValidationContext) -> RuleWorkflowStarting: ...
