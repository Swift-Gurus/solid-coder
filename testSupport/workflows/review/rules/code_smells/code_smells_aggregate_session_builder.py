"""Builds the aggregate Code Smells session of a flow test."""

import tempfile
import unittest
from pathlib import Path

from harness.project_context import ProjectDirectory
from harness.support.operation_workflow_integration_driver import (
    OperationWorkflowIntegrationDriver,
)
from source.source_operation_registrations_factory import (
    SourceOperationRegistrationsFactory,
)

from testSupport.workflows.review.rules.code_smells.aggregate_batch_submitter import (
    AggregateBatchSubmitter,
)
from testSupport.workflows.review.rules.code_smells.aggregate_declaration_responses import (
    AggregateDeclarationResponses,
)
from testSupport.workflows.review.rules.code_smells.aggregate_result_assertions import (
    AggregateResultAssertions,
)
from testSupport.workflows.review.rules.code_smells.aggregate_run_events import (
    AggregateRunEvents,
)
from testSupport.workflows.review.rules.code_smells.code_smells_aggregate_session import (
    CodeSmellsAggregateSession,
)

_WORKFLOW = """
id: aggregate-code-smells
name: Aggregate Code Smells
max_turns: 10
execution: {mode: aggregate}
presentation: {mode: combined}
steps:
  - id: targets
    prompt: Identify the prepared review files.
    outputs:
      - name: files
        type: data
        schema: {type: array, items: {type: object}}
  - include: {workflow: code-smells}
    as: checks
    depends_on: [targets]
    for_each:
      source: "{{steps.targets.outputs.files}}"
      mode: batch
      label: "{{item.target.name}}"
    with:
      review_unit: "{{item}}"
"""

"""
solid-name: CodeSmellsAggregateSessionBuilder
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Starts an aggregate Code Smells review of two files in a temporary project and prepares the helpers used to drive it.
"""


class CodeSmellsAggregateSessionBuilder:
    def __init__(self, plugin_root: Path) -> None:
        self._plugin_root = plugin_root

    def build(self, case: unittest.TestCase) -> CodeSmellsAggregateSession:
        temporary = tempfile.TemporaryDirectory()
        case.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        driver = OperationWorkflowIntegrationDriver(
            root,
            SourceOperationRegistrationsFactory(ProjectDirectory(path=root)).make(),
            self._plugin_root,
        )
        driver.write_workflow(_WORKFLOW)
        code = (
            self._plugin_root
            / "testSupport/flow-engine/rules/code-smells/fixtures/fixture-1.swift"
        ).read_text()
        submitter = AggregateBatchSubmitter(driver)
        initial = driver.start()
        started = submitter.submit(
            initial.steps[0],
            {
                "files": [
                    {
                        "target": {
                            "name": name,
                            "code": code,
                            "source_identity": str(root / (name + ".swift")),
                        }
                    }
                    for name in ["Alpha", "Beta"]
                ]
            },
        )
        run_directory = root / "runs" / initial.run_id
        events = AggregateRunEvents(run_directory)
        return CodeSmellsAggregateSession(
            root=root,
            driver=driver,
            code=code,
            started=started,
            submitter=submitter,
            responses=AggregateDeclarationResponses(events),
            assertions=AggregateResultAssertions(case, run_directory, events),
        )
