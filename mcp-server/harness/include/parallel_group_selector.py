"""Selects the active parallel group from the resolved workflow and run history."""

from typing import Protocol

from harness.delegation.workflow_invocation import WorkflowInvocation
from harness.include.include_alias_group import IncludeAliasGroup
from harness.include.parallel_group_prerequisite_checker import (
    ParallelGroupPrerequisiteChecking,
)
from harness.include.parallel_group_readiness import ParallelGroupReadiness
from harness.include.parallel_group_scope import ParallelGroupScope
from harness.models import FlowDef, RunState
from harness.step.step_dependency_checking import StepDependencyChecking

"""
solid-name: ParallelGroupSelecting
solid-category: abstraction
solid-spec: [SPEC-081]
solid-description: Contract for selecting the admitted or newly ready parallel group of a workflow.
"""


class ParallelGroupSelecting(Protocol):
    def select(
        self,
        flow: FlowDef,
        state: RunState,
        invocations: list[WorkflowInvocation],
        blocked_groups: list[IncludeAliasGroup],
    ) -> ParallelGroupReadiness: ...


"""
solid-name: ParallelGroupSelector
solid-category: service
solid-spec: [SPEC-081]
solid-description: Selects one parallel boundary from its resolved membership and durable execution progress.
"""


class ParallelGroupSelector(ParallelGroupSelecting):
    def __init__(
        self,
        dependencies: StepDependencyChecking,
        prerequisites: ParallelGroupPrerequisiteChecking,
    ) -> None:
        self._dependencies = dependencies
        self._prerequisites = prerequisites

    def select(
        self,
        flow: FlowDef,
        state: RunState,
        invocations: list[WorkflowInvocation],
        blocked_groups: list[IncludeAliasGroup],
    ) -> ParallelGroupReadiness:
        boundaries = [group for group in flow.alias_groups if group.parallel_boundary]
        if not boundaries:
            return ParallelGroupReadiness()
        pending = state.delegations.expanded - state.delegations.completed
        planned = {invocation.include_coordinate for invocation in invocations}
        finished = state.completed.keys() | state.skipped.keys()
        started = finished | set(state.running)
        ready_steps = {
            step.id
            for step in flow.steps
            if step.id not in finished
            and self._dependencies.dependencies_met(step, state)
        }
        active = None
        continuing = None
        ready = None
        withheld_steps: set[str] = set()
        withheld_delegations: set[str] = set()
        for boundary in boundaries:
            members = [
                group
                for group in [*flow.alias_groups, *blocked_groups]
                if group.alias == boundary.alias
                or boundary.alias in group.parallel_ancestors
            ]
            scope = ParallelGroupScope(
                alias=boundary.alias,
                step_ids=frozenset(
                    step for group in members for step in group.member_ids
                ),
                delegation_aliases=frozenset(
                    group.alias for group in members if group.delegation is not None
                ),
            )
            if scope.delegation_aliases & pending:
                active = active or scope
                continue
            if not self._prerequisites.met(
                members,
                [step for step in flow.steps if step.id in scope.step_ids],
                state,
            ):
                withheld_steps.update(scope.step_ids)
                withheld_delegations.update(scope.delegation_aliases)
                continue
            if scope.delegation_aliases & planned or scope.step_ids & ready_steps:
                if (
                    scope.delegation_aliases & state.delegations.expanded
                    or scope.step_ids & started
                ):
                    continuing = continuing or scope
                else:
                    ready = ready or scope
        return ParallelGroupReadiness(
            active=active or continuing or ready,
            entered=active is not None or continuing is not None,
            withheld_steps=frozenset(withheld_steps),
            withheld_delegations=frozenset(withheld_delegations),
        )
