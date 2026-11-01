"""Records the package root and described targets."""

from pathlib import Path

from pydantic import BaseModel, ConfigDict
from source.analysis.provenance.native.module_context.swift_package_target import (
    SwiftPackageTarget,
)

"""
solid-name: SwiftPackageDescription
solid-category: model
solid-spec: [SPEC-075]
solid-description: Represents a Swift package root and its targets.
"""


class SwiftPackageDescription(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True)

    path: Path
    targets: list[SwiftPackageTarget]
