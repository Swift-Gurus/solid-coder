"""Models the semantic compiler-options request."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field
from source.analysis.provenance.session.parameters.sourcekit_document_identifier import (
    SourceKitDocumentIdentifier,
)

"""
solid-name: SourceKitOptionsParameters
solid-category: model
solid-spec: [SPEC-075]
solid-description: Requests the compiler settings associated with a semantic document.
"""


class SourceKitOptionsParameters(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", populate_by_name=True)

    text_document: SourceKitDocumentIdentifier = Field(alias="textDocument")
    prepare_target: Literal[False] = Field(default=False, alias="prepareTarget")
    allow_fallback_settings: Literal[True] = Field(
        default=True, alias="allowFallbackSettings"
    )
