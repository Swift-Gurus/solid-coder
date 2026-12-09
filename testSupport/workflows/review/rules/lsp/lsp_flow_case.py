"""Defines the shared setup of LSP rule flow suites."""

from __future__ import annotations

from pathlib import Path

from testSupport.workflows.review.rules.lsp.lsp_validation_scenario import (
    LSP_VALIDATION_SCENARIO,
)
from testSupport.workflows.review.rules.lsp.lsp_workflow_runner_factory import (
    LspWorkflowRunnerFactory,
)
from testSupport.workflows.review.rules.lsp.lsp_workflow_starter_factory import (
    LspWorkflowStarterFactory,
)
from testSupport.workflows.review.validation.rule_validation_flow_case import (
    RuleValidationFlowCase,
)

"""
solid-name: LspFlowCase
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Prepares the Liskov substitution rule scenario with source-derived review units for LSP flow suites.
"""


class LspFlowCase(RuleValidationFlowCase):
    PROJECT_ROOT = Path(__file__).resolve().parents[5]
    SCENARIO = LSP_VALIDATION_SCENARIO
    STARTERS = LspWorkflowStarterFactory()
    RUNNERS = LspWorkflowRunnerFactory()
