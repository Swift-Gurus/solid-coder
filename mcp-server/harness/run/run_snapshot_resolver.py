"""Resolves one workflow-run snapshot."""

from __future__ import annotations

from dataclasses import replace

from harness.aggregate.aggregate_ready_step_expanding import AggregateReadyStepExpanding
from harness.attempt.attempt_exhaustion_evaluating import AttemptExhaustionEvaluating
from harness.delegation.delegation_state_reader import DelegationStateReading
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
        delegations: DelegationStateReading | None = None,
        attempts: AttemptExhaustionEvaluating | None = None,
    ) -> None:
        self._event_replayer = event_replayer
        self._context_builder = context_builder
        self._step_resolver = step_resolver
        self._results_context_builder = results_context_builder
        self._dag_runner = dag_runner
        self._aggregate_ready_steps = aggregate_ready_steps
        self._delegations = delegations
        self._attempts = attempts

    def resolve(
        self,
        events_path: str,
        flow_def: FlowDef,
        params: dict,
        *,
        step_ids: set[str] | None = None,
    ) -> RunSnapshot:
        run_state = self._event_replayer.replay(events_path)
        if self._delegations is not None and run_state.run_id is not None:
            run_state = replace(
                run_state, delegations=self._delegations.read(run_state.run_id)
            )
        if run_state.delegations.closure is not None or run_state.status in {
            "done",
            "failed",
            "timed_out",
            "cancelled",
        }:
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
        if (
            run_state.delegations.outstanding
            and self._attempts is not None
            and self._attempts.evaluate(executable_flow, run_state) is not None
        ):
            return RunSnapshot(
                run_state=run_state,
                flow_def=executable_flow,
                invocations=materialization.invocations,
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
            invocations=materialization.invocations,
            aggregate_phases=expansion.phases,
        )
