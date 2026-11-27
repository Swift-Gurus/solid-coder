from harness.aggregate.aggregate_step_schema_building import AggregateStepSchemaBuilding
from harness.step.step_result import StepResult
from harness.submissions.flat_submission_schema_rendering import (
    FlatSubmissionSchemaRendering,
)
from serialization.json_serializer import JsonSerializing

"""
solid-name: FlatSubmissionSchemaRenderer
solid-category: service
solid-spec: [SPEC-079]
solid-description: Presents shared named-output contracts in one flat submission schema.
"""


class FlatSubmissionSchemaRenderer(FlatSubmissionSchemaRendering):
    def __init__(
        self, schemas: AggregateStepSchemaBuilding, serializer: JsonSerializing
    ) -> None:
        self._schemas = schemas
        self._serializer = serializer

    def render(self, steps: list[StepResult]) -> str:
        definitions = {}
        for step in steps:
            authored = step.authored_step
            if authored is None:
                raise ValueError("Flat presentation requires authored outputs")
            contract = self._schemas.build(authored).model_dump(by_alias=True)
            if contract not in definitions.values():
                name = (
                    f"{authored.workflow_id}/{authored.step_id}/{len(definitions) + 1}"
                )
                definitions[name] = contract
        schema = {
            "type": "object",
            "additionalProperties": False,
            "required": ["submissions"],
            "properties": {
                "submissions": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "additionalProperties": False,
                        "required": ["id", "result"],
                        "properties": {
                            "id": {
                                "type": "string",
                                "minLength": 1,
                                "description": "Copy the ID from the pending task. Use each ID at most once.",
                            },
                            "result": {
                                "anyOf": [
                                    {
                                        "$ref": "#/$defs/"
                                        + name.replace("~", "~0").replace("/", "~1")
                                    }
                                    for name in definitions
                                ]
                            },
                        },
                    },
                }
            },
            "$defs": definitions,
        }
        return self._serializer.serialize(schema)
