"""Identifies an existing source in one selected Swift module."""

from pathlib import Path

from pydantic import BaseModel, ConfigDict

"""
solid-name: SwiftPackageModuleMember
solid-category: model
solid-spec: [SPEC-075]
solid-description: Identifies an existing source in one selected Swift module.
"""


class SwiftPackageModuleMember(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True)

    source: Path
    module_name: str
