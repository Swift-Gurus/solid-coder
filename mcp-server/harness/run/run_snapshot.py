"""Defines one resolved workflow-run snapshot."""

from __future__ import annotations

from dataclasses import dataclass, field

from harness.aggregate.aggregate_phase import AggregatePhase
from harness.delegation.workflow_invocation import WorkflowInvocation
from harness.include.parallel_group_scope import ParallelGroupScope
from harness.models import FlowDef, RunState, StepInstance

"""
solid-name: RunSnapshot
solid-category: model
solid-spec: [SPEC-031, SPEC-037]
solid-description: Captures run state, its executable workflow definition, and the ready instances derived from that same definition.
"""


@dataclass(frozen=True)
class RunSnapshot:
    run_state: RunState
    flow_def: FlowDef
    ready: list[StepInstance] = field(default_factory=list)
    aggregate_phases: list[AggregatePhase] = field(default_factory=list)
    invocations: list[WorkflowInvocation] = field(default_factory=list)
    parallel_group: ParallelGroupScope | None = None
    withheld_delegations: frozenset[str] = frozenset()
