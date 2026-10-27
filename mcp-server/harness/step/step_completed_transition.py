"""Applies a step-completed event to reconstructed state."""

from harness.include.included_workflow_step_completion import (
    IncludedWorkflowStepCompletion,
)
from harness.serialization.structured_model_decoding import StructuredModelDecoding
from harness.step.step_completed_event import StepCompletedEvent
from harness.step.step_instance_completion import StepInstanceCompletion
from harness.step.step_instance_output_aggregating import StepInstanceOutputAggregating
from harness.step.step_outputs_building import StepOutputsBuilding

"""
solid-name: StepCompletedTransition
solid-category: service
solid-spec: [SPEC-030]
solid-description: Records validated step outputs and removes the completed step from active execution.
"""


class StepCompletedTransition:
    def __init__(
        self,
        event_decoder: StructuredModelDecoding[StepCompletedEvent],
        step_outputs_builder: StepOutputsBuilding,
        output_aggregator: StepInstanceOutputAggregating,
    ) -> None:
        self._event_decoder = event_decoder
        self._step_outputs_builder = step_outputs_builder
        self._output_aggregator = output_aggregator

    def apply(self, state: dict, event: dict) -> None:
        completion_event = self._event_decoder.decode(
            event,
            "step-completed event",
        )
        step_id = completion_event.step_id or completion_event.instance_id
        outputs = self._step_outputs_builder.build(completion_event.outputs)
        if completion_event.metric_derivation is not None:
            state.setdefault("metric_derivations", {})[step_id] = (
                completion_event.metric_derivation
            )
        if (
            completion_event.workflow_instance_id is not None
            and completion_event.local_step_id is not None
        ):
            state.setdefault("included_workflow_completions", []).append(
                IncludedWorkflowStepCompletion(
                    workflow_instance_id=completion_event.workflow_instance_id,
                    parent_workflow_instance_id=(
                        completion_event.parent_workflow_instance_id
                    ),
                    local_step_id=completion_event.local_step_id,
                    execution_step_id=step_id,
                    instance_id=completion_event.instance_id,
                    workflow_source_index=completion_event.workflow_source_index,
                    item=completion_event.item,
                    outputs=outputs,
                )
            )

        if completion_event.iteration_index is None:
            state["completed"][step_id] = outputs
        else:
            completed_instances = state.setdefault("completed_instances", {})
            completed_instances[completion_event.instance_id] = StepInstanceCompletion(
                step_id=step_id,
                instance_id=completion_event.instance_id,
                iteration_index=completion_event.iteration_index,
                item=completion_event.item,
                outputs=outputs,
            )
            if completion_event.parent_completed:
                matching_completions = [
                    completion
                    for completion in completed_instances.values()
                    if completion.step_id == step_id
                ]
                state["completed"][step_id] = (
                    outputs
                    if completion_event.empty_collection
                    else self._output_aggregator.aggregate(matching_completions)
                )

        if step_id in state["running"]:
            state["running"].remove(step_id)
