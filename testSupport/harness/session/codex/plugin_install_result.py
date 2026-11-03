"""Projects plugin installation output required for isolated trust."""

from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field

"""
solid-name: CodexPluginInstallResult
solid-category: model
solid-spec: [SPEC-077]
solid-description: Identifies the installed plugin location returned by provisioning.
"""


class CodexPluginInstallResult(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True)
    installed_path: Path = Field(alias="installedPath")
