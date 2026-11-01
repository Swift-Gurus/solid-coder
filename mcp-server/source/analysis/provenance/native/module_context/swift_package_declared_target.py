"""Records declared target membership restrictions."""

from pathlib import Path

from pydantic import AliasChoices, BaseModel, ConfigDict, Field, JsonValue

"""
solid-name: SwiftPackageDeclaredTarget
solid-category: model
solid-spec: [SPEC-075]
solid-description: Records declared target membership restrictions.
"""


class SwiftPackageDeclaredTarget(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True)

    name: str
    type: str
    exclude: list[Path] = Field(default_factory=list)
    sources: list[Path] | None = None
    resources: list[JsonValue] = Field(default_factory=list)
    plugins: list[JsonValue] = Field(
        default_factory=list, validation_alias=AliasChoices("pluginUsages", "plugins")
    )
