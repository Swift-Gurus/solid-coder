"""Construction contract for captured Codex session capabilities."""

from collections.abc import Callable
from pathlib import Path
from typing import Protocol

from testSupport.harness.session.codex.components import CodexSessionComponents
from testSupport.harness.session.codex.session_executing import CodexSessionExecuting
from testSupport.harness.session.live_session_request import LiveSessionRequest

"""
solid-name: CodexSessionComponentsCreating
solid-category: abstraction
solid-description: Contract for constructing isolated Codex session capabilities.
"""


class CodexSessionComponentsCreating(Protocol):
    def make_components(
        self,
        *,
        execution: CodexSessionExecuting | None = None,
        prepare: Callable[[Path, LiveSessionRequest], dict[str, str]] | None = None,
        provision: Callable[[LiveSessionRequest, dict[str, str], Path], None]
        | None = None,
    ) -> CodexSessionComponents: ...
