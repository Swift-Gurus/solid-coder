"""Requests completion of pending build-system updates."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

"""
solid-name: SourceKitSynchronizeParameters
solid-category: model
solid-spec: [SPEC-075]
solid-description: Requests completion of pending build-system updates.
"""


class SourceKitSynchronizeParameters(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", populate_by_name=True)

    build_server_updates: Literal[True] = Field(
        default=True, alias="buildServerUpdates"
    )
