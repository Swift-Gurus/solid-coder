"""Decodes the native provider's symbol category."""

from pydantic import BaseModel, ConfigDict, Field

"""
solid-name: NativeSourceKitWireKind
solid-category: model
solid-spec: [SPEC-075]
solid-description: Records the native provider symbol category without inferring missing categories.
"""


class NativeSourceKitWireKind(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True)

    kind: str | None = Field(default=None, validation_alias="key.kind")
