from dataclasses import replace

from common.optional_value import OptionalValue
from harness.aggregate.aggregate_batch_step_group_identity import (
    AggregateBatchStepGroupIdentity,
)
from harness.aggregate.aggregate_batch_step_presentation import (
    AggregateBatchStepPresentation,
)
from harness.aggregate.aggregate_step_presentation_building import (
    AggregateStepPresentationBuilding,
)
from harness.flow.flow_def import FlowDef
from harness.step.authored_step_coordinate import AuthoredStepCoordinate
from harness.step.step_instance import StepInstance
from harness.workflow.workflow_step_finder import WorkflowStepFinding

"""
solid-name: AggregateStepPresentationBuilder
solid-category: service
solid-spec: [SPEC-079]
solid-description: Attaches authored aggregate coordinates and model context to existing step instances.
"""


class AggregateStepPresentationBuilder(AggregateStepPresentationBuilding):
    def __init__(self, step_finder: WorkflowStepFinding) -> None:
        self._step_finder = step_finder

    def build(
        self,
        flow: FlowDef,
        boundary_id: str,
        seed: StepInstance,
    ) -> StepInstance:
        workflow_instance = seed.workflow_instance
        workflow_alias = flow.workflow_id
        presentation_boundary_id = boundary_id
        item_label = (
            OptionalValue.from_nullable(seed.batch)
            .map(lambda batch: batch.label)
            .value_or(seed.instance_id if seed.is_for_each else flow.workflow_id)
        )
        if workflow_instance is not None:
            workflow_alias = workflow_instance.alias
            if workflow_instance.combined_presentation is not None:
                workflow_alias = workflow_instance.combined_presentation.rule_alias
                presentation_boundary_id = (
                    workflow_instance.combined_presentation.group_alias
                )
            item_label = (
                seed.batch.label
                if seed.batch is not None
                else seed.instance_id
                if seed.is_for_each
                else workflow_instance.instance_id
            )

        step = self._step_finder.find(flow, seed.step_id)
        authored_prompt = seed.authored_prompt or seed.prompt
        authored_step_id = step.id
        if workflow_instance is not None:
            authored_step_id = workflow_instance.steps.require_execution(
                step.id
            ).local_step_id
        return replace(
            seed,
            batch=AggregateBatchStepPresentation(
                group=AggregateBatchStepGroupIdentity(
                    presentation_boundary_id=presentation_boundary_id
                ),
                label=item_label,
                workflow_alias=workflow_alias,
                authored_step=AuthoredStepCoordinate(
                    workflow_id=workflow_alias,
                    step_id=authored_step_id,
                    prompt=authored_prompt,
                    outputs=step.outputs,
                    context=seed.presentation_context,
                    target=seed.presentation_target,
                    shared_prompt=seed.presentation_prompt,
                ),
            ),
        )
