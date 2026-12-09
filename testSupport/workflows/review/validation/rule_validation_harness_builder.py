"""Builds the harness of one rule validation suite."""

import tempfile
import unittest
from pathlib import Path

from harness.project_context import ProjectDirectory
from harness.run.flow_run_orchestrator_factory import FlowRunOrchestratorFactory
from harness.run.runs_base_dir_resolver import RunsBaseDirResolver
from harness.session.static_session_id_reader import StaticSessionIdReader
from source.source_operation_registrations_factory import (
    SourceOperationRegistrationsFactory,
)

from testSupport.shared.git_fixture.git_working_tree_fixture import (
    GitWorkingTreeFixture,
)
from testSupport.workflows.review.validation.bundled_rule_workflow_loader import (
    BundledRuleWorkflowLoader,
)
from testSupport.workflows.review.validation.rule_applicability_assertions import (
    RuleApplicabilityAssertions,
)
from testSupport.workflows.review.validation.rule_instruction_block_reader import (
    RuleInstructionBlockReader,
)
from testSupport.workflows.review.validation.rule_metric_audit_assertions import (
    RuleMetricAuditAssertions,
)
from testSupport.workflows.review.validation.rule_metric_step_output_provider import (
    RuleMetricStepOutputProvider,
)
from testSupport.workflows.review.validation.rule_prompt_assertions import (
    RulePromptAssertions,
)
from testSupport.workflows.review.validation.rule_result_file_reader import (
    RuleResultFileReader,
)
from testSupport.workflows.review.validation.rule_scoring_assertions import (
    RuleScoringAssertions,
)
from testSupport.workflows.review.validation.rule_validation_context import (
    RuleValidationContext,
)
from testSupport.workflows.review.validation.rule_validation_harness import (
    RuleValidationHarness,
)
from testSupport.workflows.review.validation.rule_validation_scenario import (
    RuleValidationScenario,
)
from testSupport.workflows.review.validation.rule_workflow_completer import (
    RuleWorkflowCompleter,
)
from testSupport.workflows.review.validation.rule_workflow_runner_making import (
    RuleWorkflowRunnerMaking,
)
from testSupport.workflows.review.validation.rule_workflow_starter_making import (
    RuleWorkflowStarterMaking,
)

"""
solid-name: RuleValidationHarnessBuilder
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Prepares an isolated rule-validation context for one executable rule scenario.
"""


class RuleValidationHarnessBuilder:
    def __init__(
        self,
        plugin_root: Path,
        scenario: RuleValidationScenario,
        starters: RuleWorkflowStarterMaking,
        runners: RuleWorkflowRunnerMaking,
    ) -> None:
        self._plugin_root = plugin_root
        self._scenario = scenario
        self._starters = starters
        self._runners = runners

    def build(self, case: unittest.TestCase) -> RuleValidationHarness:
        temporary = tempfile.TemporaryDirectory()
        case.addCleanup(temporary.cleanup)
        project_root = Path(temporary.name).resolve()
        GitWorkingTreeFixture(project_root).initialize()
        project_directory = ProjectDirectory(path=project_root)
        workflow_id = self._scenario.workflow_id
        orchestrator = FlowRunOrchestratorFactory(
            base_dir_resolver=RunsBaseDirResolver(project_dir_fn=lambda: project_root),
            plugin_root=self._plugin_root,
            session_reader=StaticSessionIdReader(f"spec-039-{workflow_id}-test"),
            operation_registrations=SourceOperationRegistrationsFactory(
                project_directory=project_directory,
            ).make(),
        ).build()
        context = RuleValidationContext(
            project_root=project_root,
            project_directory=project_directory,
            orchestrator=orchestrator,
            scenario=self._scenario,
        )
        outputs = RuleMetricStepOutputProvider(self._scenario)
        starter = self._starters.make(context)
        runner = self._runners.make(
            context, starter, RuleWorkflowCompleter(orchestrator, outputs)
        )
        results = RuleResultFileReader(project_root, workflow_id)
        scoring = RuleScoringAssertions(case, self._scenario)
        return RuleValidationHarness(
            project_root=project_root,
            project_directory=project_directory,
            orchestrator=orchestrator,
            fixture=starter.fixture(),
            starter=starter,
            runner=runner,
            outputs=outputs,
            results=results,
            workflows=BundledRuleWorkflowLoader(self._plugin_root, project_directory),
            prompts=RulePromptAssertions(
                case, self._scenario, RuleInstructionBlockReader()
            ),
            scoring=scoring,
            applicability=RuleApplicabilityAssertions(case, self._scenario),
            audit=RuleMetricAuditAssertions(
                case, self._scenario, runner, orchestrator, results, scoring
            ),
        )
