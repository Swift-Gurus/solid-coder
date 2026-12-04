"""
solid-name: SpecsConfig
solid-category: model
solid-description: Defines the default root and filename convention for specifications.
"""

from pydantic import BaseModel, ConfigDict, Field


class SpecsConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    root: str | None = Field(default=None, exclude_if=lambda value: value is None)
    prefix: str = Field(default="SPEC", pattern=r"^[\w-]*$")
    extension: str = Field(default=".spec", pattern=r"^\.[\w.-]+$")
    number_width: int = Field(default=3, gt=0, strict=True)
