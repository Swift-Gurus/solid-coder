"""Records a described Swift package target and its existing sources."""

from pathlib import Path

from pydantic import BaseModel, ConfigDict

"""
solid-name: SwiftPackageTarget
solid-category: model
solid-spec: [SPEC-075]
solid-description: Records a described Swift package target and its existing sources.
"""


class SwiftPackageTarget(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True)

    name: str
    c99name: str
    module_type: str
    path: Path
    sources: list[Path]
