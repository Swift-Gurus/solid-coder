from harness.aggregate.aggregate_phase import AggregateExpansion, AggregatePhase
from harness.aggregate.aggregate_phase_materializing import AggregatePhaseMaterializing
from harness.aggregate.aggregate_step_presentation_building import (
    AggregateStepPresentationBuilding,
)
from harness.flow.flow_def import FlowDef
from harness.step.step_instance import StepInstance
from harness.workflow.workflow_run_context import WorkflowRunContext

"""
solid-name: AggregatePhasePresentationDecorator
solid-category: service
solid-spec: [SPEC-079]
solid-description: Adds aggregate presentation to materialized phase instances.
"""


class AggregatePhasePresentationDecorator(AggregatePhaseMaterializing):
    def __init__(
        self,
        delegate: AggregatePhaseMaterializing,
        presentation: AggregateStepPresentationBuilding,
    ) -> None:
        self._delegate = delegate
        self._presentation = presentation

    def materialize(
        self,
        flow: FlowDef,
        phase: AggregatePhase,
        ready: list[StepInstance],
        context: WorkflowRunContext,
    ) -> AggregateExpansion:
        expansion = self._delegate.materialize(flow, phase, ready, context)
        return AggregateExpansion(
            ready=[
                self._presentation.build(flow, phase.boundary_id, seed)
                for seed in expansion.ready
            ],
            phases=expansion.phases,
        )
