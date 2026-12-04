from pathlib import Path

from harness.delegation.session.linked_session_backend import LinkedSessionBackend
from health.config.solid_coder_config import SolidCoderConfig

"""
solid-name: UnavailableLinkedSessionBackend
solid-category: adapter
solid-spec: [SPEC-080]
solid-description: Reports an unavailable workflow MCP capability to the session supervisor.
"""


class UnavailableLinkedSessionBackend(LinkedSessionBackend):
    def __init__(self, reason: str) -> None:
        self._reason = reason

    def run(
        self, project: Path, run_id: str, prompt: str, config: SolidCoderConfig
    ) -> str | None:
        return self._reason
