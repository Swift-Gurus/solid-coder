"""Projects CLI events required to identify the child session."""

from pydantic import BaseModel, ConfigDict, Field

"""
solid-name: CodexProcessEvent
solid-category: model
solid-spec: [SPEC-077]
solid-description: Represents child-session identity observations in process output.
"""


class CodexProcessEvent(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True)
    event_type: str = Field(alias="type")
    thread_id: str | None = None
