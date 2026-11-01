"""Declares semantic client capabilities."""

from pydantic import BaseModel, ConfigDict, Field
from source.analysis.provenance.session.parameters.sourcekit_general_capabilities import (
    SourceKitGeneralCapabilities,
)

"""
solid-name: SourceKitClientCapabilities
solid-category: model
solid-spec: [SPEC-075]
solid-description: Declares semantic client capabilities.
"""


class SourceKitClientCapabilities(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", populate_by_name=True)

    general: SourceKitGeneralCapabilities = Field(
        default_factory=SourceKitGeneralCapabilities
    )
