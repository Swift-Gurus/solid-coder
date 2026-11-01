"""Identifies a semantic document."""

from pydantic import BaseModel, ConfigDict

"""
solid-name: SourceKitDocumentIdentifier
solid-category: model
solid-spec: [SPEC-075]
solid-description: Identifies a semantic document.
"""


class SourceKitDocumentIdentifier(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True)

    uri: str
