"""Models the document-open notification."""

from pydantic import BaseModel, ConfigDict, Field
from source.analysis.provenance.session.parameters.sourcekit_text_document_item import (
    SourceKitTextDocumentItem,
)

"""
solid-name: SourceKitDidOpenParameters
solid-category: model
solid-spec: [SPEC-075]
solid-description: Models the document-open notification.
"""


class SourceKitDidOpenParameters(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", populate_by_name=True)

    text_document: SourceKitTextDocumentItem = Field(alias="textDocument")
