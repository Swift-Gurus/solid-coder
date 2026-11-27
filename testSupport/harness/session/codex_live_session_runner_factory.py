"""Provides isolated Codex sessions through shared component assembly."""

from collections.abc import Callable
from pathlib import Path

from testSupport.harness.session.codex.components import CodexSessionComponents
from testSupport.harness.session.codex.components_creating import (
    CodexSessionComponentsCreating,
)
from testSupport.harness.session.codex.components_factory import (
    CodexSessionComponentsFactory,
)
from testSupport.harness.session.codex.session_executing import CodexSessionExecuting
from testSupport.harness.session.codex_live_session_runner import CodexLiveSessionRunner
from testSupport.harness.session.live_session_request import LiveSessionRequest

"""
solid-name: CodexLiveSessionRunnerFactory
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Provides isolated Codex integration sessions.
"""


class CodexLiveSessionRunnerFactory:
    def __init__(
        self, components: CodexSessionComponentsCreating | None = None
    ) -> None:
        self._components = (
            components if components is not None else CodexSessionComponentsFactory()
        )

    def make(self) -> CodexLiveSessionRunner:
        return self._components.make_components().runner

    def make_components(
        self,
        *,
        execution: CodexSessionExecuting | None = None,
        prepare: Callable[[Path, LiveSessionRequest], dict[str, str]] | None = None,
        provision: Callable[[LiveSessionRequest, dict[str, str], Path], None]
        | None = None,
    ) -> CodexSessionComponents:
        return self._components.make_components(
            execution=execution, prepare=prepare, provision=provision
        )
