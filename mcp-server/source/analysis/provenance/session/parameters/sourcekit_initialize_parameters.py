"""Models the semantic initialization request."""

from pydantic import BaseModel, ConfigDict, Field
from source.analysis.provenance.session.parameters.sourcekit_client_capabilities import (
    SourceKitClientCapabilities,
)
from source.analysis.provenance.session.parameters.sourcekit_initialization_options import (
    SourceKitInitializationOptions,
)

"""
solid-name: SourceKitInitializeParameters
solid-category: model
solid-spec: [SPEC-075]
solid-description: Models the semantic initialization request.
"""


class SourceKitInitializeParameters(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", populate_by_name=True)

    root_uri: str = Field(alias="rootUri")
    process_id: None = Field(default=None, alias="processId")
    capabilities: SourceKitClientCapabilities = Field(
        default_factory=SourceKitClientCapabilities
    )
    initialization_options: SourceKitInitializationOptions = Field(
        default_factory=SourceKitInitializationOptions, alias="initializationOptions"
    )
