from pathlib import Path
from typing import Protocol

from health.config.solid_coder_config import SolidCoderConfig

"""
solid-name: LinkedSessionBackend
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for executing a linked workflow assignment through a selected session backend.
"""


class LinkedSessionBackend(Protocol):
    def run(
        self, project: Path, run_id: str, prompt: str, config: SolidCoderConfig
    ) -> str | None: ...
