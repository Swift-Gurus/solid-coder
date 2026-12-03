"""Provides a configurable run-snapshot test scenario."""

from dataclasses import replace
from unittest.mock import Mock

from harness.aggregate.aggregate_phase import AggregateExpansion
from harness.aggregate.aggregate_ready_step_expanding import AggregateReadyStepExpanding
from harness.graph.dag_running import DAGRunning
from harness.models import FlowDef, RunState, StepDef, StepInstance
from harness.run.event_replaying import EventReplaying
from harness.run.run_context_building import RunContextBuilding
from harness.run.run_snapshot_resolver import RunSnapshotResolver
from harness.workflow.dynamic_workflow_materialization import (
    DynamicWorkflowMaterialization,
)
from harness.workflow.dynamic_workflow_steps_resolving import (
    DynamicWorkflowStepsResolving,
)
from harness.workflow.workflow_context_value import WorkflowContextValue
from harness.workflow.workflow_context_values import WorkflowContextValues
from harness.workflow.workflow_results_context_building import (
    WorkflowResultsContextBuilding,
)
from harness.workflow.workflow_run_context import WorkflowRunContext

"""
solid-name: RunSnapshotResolverFixture
solid-category: unit-test
solid-spec: [SPEC-031, SPEC-081]
solid-description: Provides a run and focused collaborators for snapshot resolution tests.
"""


class RunSnapshotResolverFixture:
    def __init__(self) -> None:
        self.run_state = RunState(
            completed={}, running=[], turn_count=1, status="in_progress"
        )
        self.instance = StepInstance(
            step_id="step-a", instance_id="step-a-1", item=None, prompt="Do step-a"
        )
        self.flow_def = FlowDef(name="test_flow", max_turns=10, steps=[])
        self.context = WorkflowRunContext(
            parameters=WorkflowContextValues(
                entries=[WorkflowContextValue(name="key", value="value")]
            )
        )
        self.runtime_step = StepDef(id="review-1.inspect", prompt="Inspect value")
        self.replayer = Mock(spec=EventReplaying)
        self.replayer.replay.return_value = self.run_state
        self.context_builder = Mock(spec=RunContextBuilding)
        self.context_builder.build.return_value = self.context
        self.dag_runner = Mock(spec=DAGRunning)
        self.dag_runner.ready_steps.return_value = [self.instance]
        self.step_resolver = Mock(spec=DynamicWorkflowStepsResolving)
        self.step_resolver.resolve.return_value = DynamicWorkflowMaterialization(
            steps=[self.runtime_step],
            groups=[],
            authored_group_aliases=set(),
            authored_member_ids=set(),
        )
        self.aggregate_ready_steps = Mock(spec=AggregateReadyStepExpanding)
        self.aggregate_ready_steps.expand.return_value = AggregateExpansion(
            ready=[self.instance]
        )
        results = Mock(spec=WorkflowResultsContextBuilding)
        results.build.return_value = WorkflowContextValues()
        self.sut = RunSnapshotResolver(
            event_replayer=self.replayer,
            context_builder=self.context_builder,
            step_resolver=self.step_resolver,
            results_context_builder=results,
            dag_runner=self.dag_runner,
            aggregate_ready_steps=self.aggregate_ready_steps,
            replace_values=replace,
        )
