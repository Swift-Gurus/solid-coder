"""Regresses legacy health state leaking into the next workflow invocation."""

import os
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "mcp-server"))

from testSupport.harness.principle.harness_factory import DirectHealthChecker


@pytest.mark.parametrize("previous", [None, "review"])
@pytest.mark.parametrize("failure", [False, True])
def test_legacy_check_restores_parent_session_type(
    tmp_path, monkeypatch, previous, failure
):
    if previous is None:
        monkeypatch.delenv("SOLID_CODER_SESSION_TYPE", raising=False)
    else:
        monkeypatch.setenv("SOLID_CODER_SESSION_TYPE", previous)
    with (
        patch(
            "testSupport.harness.principle.harness_factory.LegacyHealthCheckerFactory"
        ) as factory,
        patch("testSupport.harness.principle.harness_factory.McpConfigBuilder"),
    ):
        checker = factory.return_value.make.return_value
        checker.check.return_value = []
        if failure:
            checker.check.side_effect = RuntimeError("review failed")
            with pytest.raises(RuntimeError, match="review failed"):
                DirectHealthChecker(
                    Path(__file__).resolve().parents[3], tmp_path
                ).check(
                    "struct Example {}",
                    str(tmp_path / "Example.swift"),
                    "Swift",
                    "parent",
                )
        else:
            DirectHealthChecker(Path(__file__).resolve().parents[3], tmp_path).check(
                "struct Example {}", str(tmp_path / "Example.swift"), "Swift", "parent"
            )
    actual = os.environ.get("SOLID_CODER_SESSION_TYPE")
    assert actual == previous
