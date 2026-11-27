from pydantic import BaseModel, ConfigDict

"""
solid-name: StepPresentationDeclaration
solid-category: model
solid-spec: [SPEC-079]
solid-description: Declares the model-visible context binding of one agent step.
"""


class StepPresentationDeclaration(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    context: str
