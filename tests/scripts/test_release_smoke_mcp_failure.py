"""Verifies release smoke surfaces failed MCP startup and requests."""

import sys
from pathlib import Path

import pytest

from testSupport.scripts.release_smoke_module import SMOKE

"""
solid-name: TestReleaseSmokeMcpFailure
solid-category: unit-test
solid-description: Verifies that release smoke reports both startup and RPC failures.
"""


class TestReleaseSmokeMcpFailure:
    @pytest.mark.parametrize(
        "source",
        [
            "import sys; print('missing runtime dependency', file=sys.stderr); raise SystemExit(1)",
            "import json; print(json.dumps({'id': 1, 'error': {'message': 'not initialized'}})); print(json.dumps({'id': 2, 'result': {'tools': []}}))",
        ],
    )
    def test_mcp_startup_or_rpc_failure_is_not_a_pass(
        self, tmp_path: Path, source: str
    ) -> None:
        script = tmp_path / "broken-server.py"
        script.write_text(source)

        with pytest.raises((RuntimeError, ValueError)):
            SMOKE.check_mcp(
                {"command": sys.executable, "args": [str(script)]},
                tmp_path,
                tmp_path,
                {},
            )
