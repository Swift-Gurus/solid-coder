"""Records source-backed declarations independently of compiler identities."""

from pathlib import Path
from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, ConfigDict, Field
from source.analysis.provenance.source_declaration_symbol import SourceDeclarationSymbol
from source.source_line_range import SourceLineRange
from source.source_unit_identity import SourceUnitIdentity

"""
solid-name: SourceRepositoryDeclarationSymbol
solid-category: model
solid-spec: [SPEC-075]
solid-description: Records analyzed declaration identity, exact content hash and location with existing declaration-path validation.
"""


class SourceRepositoryDeclarationSymbol(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    kind: Literal["repository_declaration"] = "repository_declaration"
    identity: SourceUnitIdentity
    declaration_path: Annotated[
        Path, AfterValidator(SourceDeclarationSymbol.validate_absolute_path)
    ]
    content_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    span: SourceLineRange
