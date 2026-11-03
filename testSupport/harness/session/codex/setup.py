"""Coordinates isolated configuration, authentication and child environment."""

from collections.abc import Callable
from pathlib import Path

from testSupport.harness.session.live_session_request import LiveSessionRequest

"""
solid-name: CodexSessionSetup
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Prepares isolated integration sessions.
"""


class CodexSessionSetup:
    def __init__(
        self,
        configure: Callable[[Path, Path], None],
        authenticate: Callable[[Path], None],
        environment: Callable[[], dict[str, str]],
    ) -> None:
        self._configure = configure
        self._authenticate = authenticate
        self._environment = environment

    def prepare(self, home: Path, request: LiveSessionRequest) -> dict[str, str]:
        self._configure(home, request.plugin_root)
        self._authenticate(home)
        environment = self._environment()
        environment["SOLID_CODER_SESSION_TYPE"] = "workflow"
        environment["CODEX_HOME"] = str(home)
        return environment
