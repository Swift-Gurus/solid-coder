from harness.aggregate.aggregate_step_schema_building import AggregateStepSchemaBuilding
from harness.step.authored_step_reading import AuthoredStepReading
from harness.submissions.flat_instruction_section_rendering import (
    FlatInstructionSectionRendering,
)
from harness.template.template_value_rendering import TemplateValueRendering
from serialization.json_serializer import JsonSerializing

"""
solid-name: FlatInstructionSectionRenderer
solid-category: utility
solid-spec: [SPEC-068]
solid-description: Formats a numbered flat instruction with its original result schema.
"""


class FlatInstructionSectionRenderer(FlatInstructionSectionRendering):
    def __init__(
        self,
        schema_builder: AggregateStepSchemaBuilding,
        serializer: JsonSerializing,
        instructions: TemplateValueRendering[AuthoredStepReading],
    ) -> None:
        self._schema_builder = schema_builder
        self._serializer = serializer
        self._instructions = instructions

    def render(self, instruction: AuthoredStepReading, number: int) -> str:
        schema = self._schema_builder.build(instruction)
        return (
            f"Instruction {number}: {instruction.workflow_id} / {instruction.step_id}\n"
            f"{self._instructions.render(instruction)}\nResult schema:\n"
            f"{self._serializer.serialize(schema.model_dump(by_alias=True))}"
        )
