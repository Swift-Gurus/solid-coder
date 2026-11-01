"""Declares the supported semantic position encoding."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

"""
solid-name: SourceKitGeneralCapabilities
solid-category: model
solid-spec: [SPEC-075]
solid-description: Declares the supported semantic position encoding.
"""


class SourceKitGeneralCapabilities(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", populate_by_name=True)

    position_encodings: tuple[Literal["utf-16"], ...] = Field(
        default=("utf-16",), alias="positionEncodings"
    )
