"""Carries evidence captured at the real client/provider boundary."""

from dataclasses import dataclass
from pathlib import Path

"""
solid-name: CapturedCodexTransport
solid-category: model
solid-spec: [SPEC-077]
solid-description: Carries real-client transport definitions, retained output and reproducibility evidence.
"""


@dataclass(frozen=True)
class CapturedCodexTransport:
    artifacts: Path
    definitions: list[dict]
    output: str
    requests: list[dict]
    calls: list[str]
    command: list[str]
    metadata_hash: str
