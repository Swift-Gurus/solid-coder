"""Coordinates durable YAML serialization of resolved workflows."""

from __future__ import annotations

from harness.condition.condition_field_rewriting import ConditionFieldRewriting
from harness.flow.flow_def import FlowDef
from harness.serialization.yaml_dumping import YamlDumping
from harness.step.step_snapshot_rewriting import StepSnapshotRewriting
from harness.workflow.workflow_output_snapshot_serializing import (
    WorkflowOutputSnapshotSerializing,
)
from harness.workflow.workflow_snapshot_converting import WorkflowSnapshotConverting
from harness.workflow.workflow_yaml_serializing import WorkflowYamlSerializing

"""
solid-name: WorkflowYamlSerializer
solid-category: boundary
solid-spec: [SPEC-031, SPEC-037, SPEC-039]
solid-description: Coordinates conversion of resolved workflows into durable YAML snapshots.
"""


class WorkflowYamlSerializer(WorkflowYamlSerializing):
    def __init__(
        self,
        snapshot_converter: WorkflowSnapshotConverting,
        condition_field_rewriter: ConditionFieldRewriting,
        step_rewriters: list[StepSnapshotRewriting],
        output_serializer: WorkflowOutputSnapshotSerializing,
        yaml_dumper: YamlDumping,
    ) -> None:
        self._snapshot_converter = snapshot_converter
        self._condition_field_rewriter = condition_field_rewriter
        self._step_rewriters = step_rewriters
        self._output_serializer = output_serializer
        self._yaml_dumper = yaml_dumper

    def serialize(self, flow_def: FlowDef) -> str:
        snapshot = self._snapshot_converter.convert(flow_def)
        self._condition_field_rewriter.rewrite(snapshot, flow_def.condition)
        if flow_def.outputs:
            snapshot["outputs"] = self._output_serializer.serialize(flow_def.outputs)
        else:
            snapshot.pop("outputs", None)

        serialized_steps = snapshot["steps"]
        for index in range(len(flow_def.steps)):
            for rewriter in self._step_rewriters:
                rewriter.rewrite(
                    serialized_steps[index],
                    flow_def.steps[index],
                )
            self._condition_field_rewriter.rewrite(
                serialized_steps[index],
                flow_def.steps[index].condition,
            )

        serialized_groups = snapshot["alias_groups"]
        for index in range(len(flow_def.alias_groups)):
            serialized_groups[index]["outputs"] = self._output_serializer.serialize(
                flow_def.alias_groups[index].outputs
            )
            self._condition_field_rewriter.rewrite(
                serialized_groups[index],
                flow_def.alias_groups[index].condition,
            )

        return self._yaml_dumper.dump(snapshot)
