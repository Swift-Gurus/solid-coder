"""Prepares credential-free local-provider client metadata."""

import shutil
from pathlib import Path

from testSupport.harness.session.live_session_request import LiveSessionRequest

"""
solid-name: OfflineStopPreparation
solid-category: unit-test
solid-description: Provides credential-free Stop integration session contexts.
"""


class OfflineStopPreparation:
    def __init__(self, metadata: Path, environment: dict[str, str]) -> None:
        self._metadata = metadata
        self._environment = environment

    def prepare(self, home: Path, request: LiveSessionRequest) -> dict[str, str]:
        shutil.copyfile(self._metadata, home / "models_cache.json")
        return self._environment | {
            "CODEX_HOME": str(home),
            "SOLID_CODER_SESSION_TYPE": "workflow",
            "CLAUDE_PROJECT_DIR": str(request.project_root),
        }
