"""Resolves one workflow-run snapshot."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace
from typing import Any

from harness.aggregate.aggregate_ready_step_expanding import AggregateReadyStepExpanding
from harness.attempt.attempt_exhaustion_evaluating import AttemptExhaustionEvaluating
from harness.delegation.delegation_state_reader import DelegationStateReading
from harness.graph.dag_running import DAGRunning
from harness.include.parallel_group_selector import ParallelGroupSelecting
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
        parallel_groups: ParallelGroupSelecting | None = None,
        replace_values: Callable[..., Any] = replace,
    ) -> None:
        self._event_replayer = event_replayer
        self._context_builder = context_builder
        self._step_resolver = step_resolver
        self._results_context_builder = results_context_builder
        self._dag_runner = dag_runner
        self._aggregate_ready_steps = aggregate_ready_steps
        self._replace_values = replace_values
        self._delegations = delegations
        self._attempts = attempts
        self._parallel_groups = parallel_groups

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
            run_state = self._replace_values(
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
        executable_flow = self._replace_values(
            flow_def,
            steps=materialization.steps,
            alias_groups=materialization.groups,
        )
        parallel = (
            self._parallel_groups.select(
                executable_flow,
                run_state,
                materialization.invocations,
                materialization.blocked_groups,
            )
            if self._parallel_groups is not None
            else None
        )
        parallel_group = parallel.active if parallel is not None else None
        withheld_steps = (
            parallel.withheld_steps if parallel is not None else frozenset()
        )
        withheld_delegations = (
            parallel.withheld_delegations if parallel is not None else frozenset()
        )
        invocations = [
            invocation
            for invocation in materialization.invocations
            if invocation.include_coordinate not in withheld_delegations
            and (
                parallel_group is None
                or invocation.include_coordinate in parallel_group.delegation_aliases
            )
        ]
        if (step_ids is None or (parallel is not None and parallel.entered)) and (
            parallel_group or withheld_steps
        ):
            step_ids = {
                step.id
                for step in executable_flow.steps
                if (step_ids is None or step.id in step_ids)
                and step.id not in withheld_steps
                and (parallel_group is None or step.id in parallel_group.step_ids)
            }
        if (
            parallel_group
            and run_state.delegations.failure
            and not run_state.delegations.outstanding
        ):
            return RunSnapshot(
                run_state=run_state,
                flow_def=executable_flow,
                parallel_group=parallel_group,
                withheld_delegations=withheld_delegations,
            )
        if (
            run_state.delegations.outstanding
            and self._attempts is not None
            and self._attempts.evaluate(executable_flow, run_state) is not None
        ):
            return RunSnapshot(
                run_state=run_state,
                flow_def=executable_flow,
                invocations=invocations,
                parallel_group=parallel_group,
                withheld_delegations=withheld_delegations,
            )
        context = self._replace_values(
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
            self._replace_values(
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
            invocations=invocations,
            parallel_group=parallel_group,
            withheld_delegations=withheld_delegations,
            aggregate_phases=expansion.phases,
        )
