"""Resolves one workflow-run snapshot."""

from __future__ import annotations

from dataclasses import replace

from harness.aggregate.aggregate_ready_step_expanding import AggregateReadyStepExpanding
from harness.graph.dag_running import DAGRunning
from harness.models import FlowDef
from harness.run.event_replaying import EventReplaying
from harness.run.run_context_building import RunContextBuilding
from harness.run.run_snapshot import RunSnapshot
from harness.run.run_snapshot_resolving import RunSnapshotResolving
from harness.workflow.dynamic_workflow_steps_resolving import (
    DynamicWorkflowStepsResolving,
)
from harness.workflow.workflow_results_context_building import (
    WorkflowResultsContextBuilding,
)

"""
solid-name: RunSnapshotResolver
solid-category: service
solid-spec: [SPEC-031, SPEC-037]
solid-description: Resolves run state, the executable workflow definition, and ready instances as one consistent snapshot.
"""


class RunSnapshotResolver(RunSnapshotResolving):
    def __init__(
        self,
        event_replayer: EventReplaying,
        context_builder: RunContextBuilding,
        step_resolver: DynamicWorkflowStepsResolving,
        results_context_builder: WorkflowResultsContextBuilding,
        dag_runner: DAGRunning,
        aggregate_ready_steps: AggregateReadyStepExpanding,
    ) -> None:
        self._event_replayer = event_replayer
        self._context_builder = context_builder
        self._step_resolver = step_resolver
        self._results_context_builder = results_context_builder
        self._dag_runner = dag_runner
        self._aggregate_ready_steps = aggregate_ready_steps

    def resolve(
        self,
        events_path: str,
        flow_def: FlowDef,
        params: dict,
        *,
        step_ids: set[str] | None = None,
    ) -> RunSnapshot:
        run_state = self._event_replayer.replay(events_path)
        if run_state.status == "failed" and run_state.error is not None:
            return RunSnapshot(run_state=run_state, flow_def=flow_def)
        context = self._context_builder.build(params, run_state)
        materialization = self._step_resolver.resolve(
            flow_def,
            run_state,
            context,
        )
        executable_flow = replace(
            flow_def,
            steps=materialization.steps,
            alias_groups=materialization.groups,
        )
        context = replace(
            context,
            workflows=self._results_context_builder.build(
                executable_flow,
                run_state,
                context,
            ),
        )
        # Newly ready automatic steps can suppress aggregate expansion. Scope
        # the frontier first so the presented aggregate can be restored.
        ready_flow = (
            replace(
                executable_flow,
                steps=[step for step in executable_flow.steps if step.id in step_ids],
            )
            if step_ids is not None
            else executable_flow
        )
        expansion = self._aggregate_ready_steps.expand(
            ready_flow,
            run_state,
            self._dag_runner.ready_steps(ready_flow, run_state, context),
            context,
        )
        return RunSnapshot(
            run_state=run_state,
            flow_def=executable_flow,
            ready=expansion.ready,
            aggregate_phases=expansion.phases,
        )
