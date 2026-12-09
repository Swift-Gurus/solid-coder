"""Defines the shared setup of executable review-rule validation suites."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path
from typing import ClassVar

_HARNESS_DIRECTORY = Path(__file__).resolve().parents[4] / "testSupport/harness"
if str(_HARNESS_DIRECTORY) not in sys.path:
    sys.path.insert(0, str(_HARNESS_DIRECTORY))

from testSupport.workflows.review.validation.named_rule_workflow_starter_factory import (
    NamedRuleWorkflowStarterFactory,
)
from testSupport.workflows.review.validation.rule_validation_harness_builder import (
    RuleValidationHarnessBuilder,
)
from testSupport.workflows.review.validation.rule_validation_scenario import (
    RuleValidationScenario,
)
from testSupport.workflows.review.validation.rule_workflow_runner_making import (
    RuleWorkflowRunnerMaking,
)
from testSupport.workflows.review.validation.rule_workflow_starter_making import (
    RuleWorkflowStarterMaking,
)
from testSupport.workflows.review.validation.scenario_rule_workflow_runner_factory import (
    ScenarioRuleWorkflowRunnerFactory,
)

"""
solid-name: RuleValidationFlowCase
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Prepares the isolated project, workflow helpers, and fixture source shared by every executable rule validation suite.
"""


class RuleValidationFlowCase(unittest.TestCase):
    __test__ = False

    PROJECT_ROOT: ClassVar[Path]
    SCENARIO: ClassVar[RuleValidationScenario]
    STARTERS: ClassVar[RuleWorkflowStarterMaking] = NamedRuleWorkflowStarterFactory()
    RUNNERS: ClassVar[RuleWorkflowRunnerMaking] = ScenarioRuleWorkflowRunnerFactory()

    def setUp(self) -> None:
        self.harness = RuleValidationHarnessBuilder(
            self.PROJECT_ROOT, self.SCENARIO, self.STARTERS, self.RUNNERS
        ).build(self)
        self.project_root = self.harness.project_root
        self.project_directory = self.harness.project_directory
        self.sut = self.harness.orchestrator
        self.review_unit = self.harness.fixture.source
        self.review_unit_name = self.harness.fixture.name
