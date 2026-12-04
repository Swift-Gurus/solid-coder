"""
solid-name: SpecsConfig
solid-category: model
solid-description: Defines the filename convention for numbered specifications.
"""

from pydantic import BaseModel, ConfigDict, Field


class SpecsConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    prefix: str = Field(default="SPEC", pattern=r"^[\w-]*$")
    extension: str = Field(default=".spec", pattern=r"^\.[\w.-]+$")
    number_width: int = Field(default=3, gt=0, strict=True)
