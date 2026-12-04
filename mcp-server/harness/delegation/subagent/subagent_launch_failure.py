"""Describes a native dispatch failure reported by the owning driver."""

from pydantic import BaseModel, ConfigDict, Field

"""
solid-name: SubagentLaunchFailure
solid-category: model
solid-spec: [SPEC-080]
solid-description: Associates native launch diagnostics with the exact opaque token that was offered.
"""


class SubagentLaunchFailure(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    delegation_id: str = Field(min_length=1)
    reason: str = Field(min_length=1, max_length=2000)
