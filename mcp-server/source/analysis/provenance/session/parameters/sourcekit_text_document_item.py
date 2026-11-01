"""Models the exact prospective Swift document overlay."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

"""
solid-name: SourceKitTextDocumentItem
solid-category: model
solid-spec: [SPEC-075]
solid-description: Models the exact prospective Swift document overlay.
"""


class SourceKitTextDocumentItem(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", populate_by_name=True)

    uri: str
    text: str
    language_id: Literal["swift"] = Field(default="swift", alias="languageId")
    version: Literal[1] = 1
