"""Records declared package targets."""

from pydantic import BaseModel, ConfigDict
from source.analysis.provenance.native.module_context.swift_package_declared_target import (
    SwiftPackageDeclaredTarget,
)

"""
solid-name: SwiftPackageManifest
solid-category: model
solid-spec: [SPEC-075]
solid-description: Records declared package targets.
"""


class SwiftPackageManifest(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True)

    targets: list[SwiftPackageDeclaredTarget]
