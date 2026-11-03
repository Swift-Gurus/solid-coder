"""Coordinates a catalog session in its isolated project."""

import os
from collections.abc import Callable
from contextlib import AbstractContextManager
from pathlib import Path
from unittest.mock import patch

from hooks.support.hook_utils import solid_coder_project_dir

from testSupport.harness.session.live_session_result import LiveSessionResult

"""
solid-name: CatalogContractExecution
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Coordinates isolated catalog session execution and verification.
"""


class CatalogContractExecution:
    def __init__(
        self,
        prepare: Callable[[], AbstractContextManager[Path]],
        session: Callable[..., LiveSessionResult],
        verify: Callable[[Path, LiveSessionResult], None],
    ) -> None:
        self._prepare = prepare
        self._session = session
        self._verify = verify

    def run(self) -> None:
        with (
            self._prepare() as root,
            patch.dict(os.environ, {"CLAUDE_PROJECT_DIR": str(root)}),
        ):
            session = self._session(project_root=root)
            self._verify(solid_coder_project_dir(root) / "runs", session)
