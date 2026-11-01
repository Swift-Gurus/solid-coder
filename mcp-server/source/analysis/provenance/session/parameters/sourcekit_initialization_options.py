"""Disables background indexing for review sessions."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

"""
solid-name: SourceKitInitializationOptions
solid-category: model
solid-spec: [SPEC-075]
solid-description: Disables background indexing for review sessions.
"""


class SourceKitInitializationOptions(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", populate_by_name=True)

    background_indexing: Literal[False] = Field(
        default=False, alias="backgroundIndexing"
    )
